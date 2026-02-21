import os
import sqlite3
import threading
import time
import queue
import serial
import cv2
import easyocr
import numpy as np
from datetime import datetime
from flask import Flask, render_template, request, jsonify

# Initialize EasyOCR
reader = easyocr.Reader(['en'], gpu=False)

app = Flask(__name__)
DB_FILE = 'parking.db'

# Hardware configurations
COM_ARDUINO = 'COM4'
COM_CAMERA = 'COM3'

# Global state
global_state = {
    "total": 4,
    "available": 4,
    "gate_status": "Closed"
}

# Shared queues for threaded communication
arduino_to_flask_queue = queue.Queue()
flask_to_arduino_queue = queue.Queue()

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    try:
        if not os.path.exists(DB_FILE):
            conn = get_db_connection()
            with open('database_schema.sql', 'r') as f:
                conn.executescript(f.read())
            conn.commit()
            conn.close()
            print("Database initialized.")
        else:
            print("Database already exists.")
    except Exception as e:
        print(f"Error initializing database: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/manage')
def manage():
    return render_template('manage.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/payment')
def payment():
    return render_template('payment.html')

# API Endpoints
@app.route('/api/slots')
def api_slots():
    return jsonify(global_state)

@app.route('/api/logs')
def api_logs():
    conn = get_db_connection()
    logs = conn.execute('''
        SELECT pl.id, rc.plate_number, pl.entry_time, pl.exit_time, pl.duration_minutes, pl.bill_amount, pl.is_paid 
        FROM parking_logs pl
        JOIN registered_cars rc ON pl.car_id = rc.id
        ORDER BY pl.entry_time DESC
        LIMIT 20
    ''').fetchall()
    conn.close()
    return jsonify([dict(ix) for ix in logs])

@app.route('/api/cars', methods=['GET', 'POST'])
def api_cars():
    if request.method == 'GET':
        conn = get_db_connection()
        cars = conn.execute('SELECT * FROM registered_cars ORDER BY id DESC').fetchall()
        conn.close()
        return jsonify([dict(ix) for ix in cars])
    elif request.method == 'POST':
        data = request.json
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO registered_cars (plate_number, owner_name, phone_number) VALUES (?, ?, ?)',
                         (data['plate_number'], data['owner_name'], data['phone_number']))
            conn.commit()
            return jsonify({"status": "success"})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 400
        finally:
            conn.close()

@app.route('/api/cars/<int:car_id>')
def api_car_by_id(car_id):
    conn = get_db_connection()
    car = conn.execute('SELECT * FROM registered_cars WHERE id = ?', (car_id,)).fetchone()
    conn.close()
    return jsonify(dict(car) if car else {})

@app.route('/api/logs/<int:car_id>')
def api_logs_by_car(car_id):
    conn = get_db_connection()
    logs = conn.execute('SELECT * FROM parking_logs WHERE car_id = ? ORDER BY entry_time DESC', (car_id,)).fetchall()
    conn.close()
    return jsonify([dict(ix) for ix in logs])

@app.route('/api/pay/<int:car_id>', methods=['POST'])
def api_pay(car_id):
    conn = get_db_connection()
    conn.execute('UPDATE registered_cars SET total_unpaid = 0.0 WHERE id = ?', (car_id,))
    conn.execute('UPDATE parking_logs SET is_paid = 1 WHERE car_id = ? AND is_paid = 0', (car_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

if __name__ == '__main__':
    from threading import Thread

    def process_plate(plate_text):
        conn = get_db_connection()
        car = conn.execute('SELECT * FROM registered_cars WHERE REPLACE(plate_number, " ", "") = ?', (plate_text.replace(" ", ""),)).fetchone()
        
        if car:
            print(f"Car {plate_text} is Registered! Opening gate...")
            # Check if entering or exiting based on logs?
            # A simple rule: if it has an uncompleted parking_log, it's exiting. Else entering.
            log = conn.execute('SELECT * FROM parking_logs WHERE car_id = ? AND exit_time IS NULL ORDER BY entry_time DESC', (car['id'],)).fetchone()
            if log:
                # Exiting
                exit_time = datetime.now()
                entry_time = datetime.strptime(log['entry_time'], '%Y-%m-%d %H:%M:%S')
                duration = (exit_time - entry_time).total_seconds() / 60.0
                bill_amount = duration * 0.1
                
                conn.execute('''
                    UPDATE parking_logs 
                    SET exit_time = ?, duration_minutes = ?, bill_amount = ? 
                    WHERE id = ?''', 
                    (exit_time.strftime('%Y-%m-%d %H:%M:%S'), int(duration), bill_amount, log['id']))
                
                conn.execute('UPDATE registered_cars SET total_unpaid = total_unpaid + ? WHERE id = ?', (bill_amount, car['id']))
                print(f"Exit recorded. Bill: ${bill_amount:.2f}")
            else:
                # Entering
                conn.execute('INSERT INTO parking_logs (car_id) VALUES (?)', (car['id'],))
                print("Entry recorded.")

            conn.commit()
            global_state['gate_status'] = "Open"
            flask_to_arduino_queue.put("GATE_OPEN\n")
            # Auto-close gate after 5s
            threading.Timer(5.0, lambda: flask_to_arduino_queue.put("GATE_CLOSE\n")).start()
            def set_gate_closed():
                global_state['gate_status'] = "Closed"
            threading.Timer(5.5, set_gate_closed).start()
        else:
            print(f"Car {plate_text} NOT Registered! Gate stays closed.")
        conn.close()

    def camera_worker():
        try:
            cam_serial = serial.Serial(COM_CAMERA, 115200, timeout=1)
            print(f"Connected to Camera on {COM_CAMERA}")
        except Exception as e:
            print(f"Camera Serial Error: {e}")
            return
            
        while True:
            if not flask_to_arduino_queue.empty():
                cmd = flask_to_arduino_queue.queue[0]
                if cmd == "CAPTURE\n":
                    flask_to_arduino_queue.get() # pop
                    cam_serial.write(b"CAPTURE\n")
                    
                    # Read JPEG data until EOF marker
                    jpeg_data = b""
                    # This is a simplified reader. For real JPEG stream, we look for 0xFF 0xD8 and 0xFF 0xD9
                    while True:
                        chunk = cam_serial.read(1024)
                        if b"EOF" in chunk:
                            jpeg_data += chunk.split(b"EOF")[0]
                            break
                        if not chunk:
                            break
                        jpeg_data += chunk
                    
                    if len(jpeg_data) > 0:
                        nparr = np.frombuffer(jpeg_data, np.uint8)
                        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                        if img is not None:
                            results = reader.readtext(img)
                            text = " ".join([res[1] for res in results])
                            print(f"OCR Detected: {text}")
                            process_plate(text)
            time.sleep(0.1)

    def arduino_worker():
        try:
            uno_serial = serial.Serial(COM_ARDUINO, 9600, timeout=1)
            print(f"Connected to Arduino on {COM_ARDUINO}")
        except Exception as e:
            print(f"Arduino Serial Error: {e}")
            return
            
        while True:
            if uno_serial.in_waiting > 0:
                line = uno_serial.readline().decode('utf-8').strip()
                if line == "ENTRY_TRIGGER":
                    print("Car at Entry! Capturing...")
                    flask_to_arduino_queue.put("CAPTURE\n")
                elif line == "EXIT_TRIGGER":
                    print("Car at Exit! Capturing...")
                    flask_to_arduino_queue.put("CAPTURE\n")
                elif line.startswith("SLOTS:"):
                    # e.g., SLOTS:3
                    av = int(line.split(":")[1])
                    global_state['available'] = av
            
            # Send commands to arduino
            while not flask_to_arduino_queue.empty():
                cmd = flask_to_arduino_queue.queue[0]
                if cmd in ["GATE_OPEN\n", "GATE_CLOSE\n"]:
                    flask_to_arduino_queue.get()
                    uno_serial.write(cmd.encode('utf-8'))
                else:
                    break # Not an arduino command
            
            time.sleep(0.1)

    init_db()
    Thread(target=camera_worker, daemon=True).start()
    Thread(target=arduino_worker, daemon=True).start()
    app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5000)
