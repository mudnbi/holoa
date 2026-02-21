CREATE TABLE IF NOT EXISTS registered_cars (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate_number TEXT UNIQUE NOT NULL,
    owner_name TEXT NOT NULL,
    phone_number TEXT NOT NULL,
    total_unpaid REAL DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS parking_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    car_id INTEGER,
    entry_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    exit_time TIMESTAMP,
    duration_minutes INTEGER DEFAULT 0,
    bill_amount REAL DEFAULT 0.0,
    is_paid BOOLEAN DEFAULT 0,
    FOREIGN KEY (car_id) REFERENCES registered_cars (id)
);

-- Insert some dummy data for testing
INSERT OR IGNORE INTO registered_cars (plate_number, owner_name, phone_number) VALUES ('22 C 79770', 'John Doe', '1234567890');
INSERT OR IGNORE INTO registered_cars (plate_number, owner_name, phone_number) VALUES ('11 A 12345', 'Jane Smith', '0987654321');
