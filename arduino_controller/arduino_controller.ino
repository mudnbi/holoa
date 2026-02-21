#include <Servo.h>

// Pins Definition
#define ENTRY_IR_PIN 2
#define EXIT_IR_PIN 3
#define SLOT1_IR_PIN 4
#define SLOT2_IR_PIN 5
#define SLOT3_IR_PIN 6
#define SLOT4_IR_PIN 7

#define SLOT1_LED_PIN 8
#define SLOT2_LED_PIN 9
#define SLOT3_LED_PIN 10
#define SLOT4_LED_PIN 11

#define SERVO_PIN 12

Servo gateServo;

// State Tracking
int entryState = HIGH;
int exitState = HIGH;
int slotsState[4] = {HIGH, HIGH, HIGH, HIGH};

int lastEntryState = HIGH;
int lastExitState = HIGH;
int lastSlotsState[4] = {HIGH, HIGH, HIGH, HIGH};

int availableSlots = 4;

void setup() {
  Serial.begin(9600);
  
  pinMode(ENTRY_IR_PIN, INPUT);
  pinMode(EXIT_IR_PIN, INPUT);
  pinMode(SLOT1_IR_PIN, INPUT);
  pinMode(SLOT2_IR_PIN, INPUT);
  pinMode(SLOT3_IR_PIN, INPUT);
  pinMode(SLOT4_IR_PIN, INPUT);

  pinMode(SLOT1_LED_PIN, OUTPUT);
  pinMode(SLOT2_LED_PIN, OUTPUT);
  pinMode(SLOT3_LED_PIN, OUTPUT);
  pinMode(SLOT4_LED_PIN, OUTPUT);
  
  gateServo.attach(SERVO_PIN);
  gateServo.write(0); // Close gate initially

  // Initial Check
  updateSlots();
}

void loop() {
  // Listen for commands from Python
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd == "GATE_OPEN") {
      gateServo.write(90); // Open gate
    } else if (cmd == "GATE_CLOSE") {
      gateServo.write(0); // Close gate
    }
  }

  // Check Entry IR
  entryState = digitalRead(ENTRY_IR_PIN);
  if (entryState == LOW && lastEntryState == HIGH) {
    // LOW means car detected for typical IR sensors
    Serial.println("ENTRY_TRIGGER");
    delay(500); // Debounce
  }
  lastEntryState = entryState;

  // Check Exit IR
  exitState = digitalRead(EXIT_IR_PIN);
  if (exitState == LOW && lastExitState == HIGH) {
    Serial.println("EXIT_TRIGGER");
    delay(500); // Debounce
  }
  lastExitState = exitState;

  // Check Slots
  bool slotChanged = false;
  
  int s1 = digitalRead(SLOT1_IR_PIN);
  if (s1 != lastSlotsState[0]) { lastSlotsState[0] = s1; slotChanged = true; }
  digitalWrite(SLOT1_LED_PIN, s1 == LOW ? LOW : HIGH); // Turn off Red LED if car is there (LOW means detected)
  // Wait, req says: "red light turns on if the car slot is empty and off if it is not empty."
  // So if no car (HIGH), LED is ON (HIGH). If car detected (LOW), LED is OFF (LOW).
  // Yes, this is exactly what it does.

  int s2 = digitalRead(SLOT2_IR_PIN);
  if (s2 != lastSlotsState[1]) { lastSlotsState[1] = s2; slotChanged = true; }
  digitalWrite(SLOT2_LED_PIN, s2 == LOW ? LOW : HIGH);

  int s3 = digitalRead(SLOT3_IR_PIN);
  if (s3 != lastSlotsState[2]) { lastSlotsState[2] = s3; slotChanged = true; }
  digitalWrite(SLOT3_LED_PIN, s3 == LOW ? LOW : HIGH);

  int s4 = digitalRead(SLOT4_IR_PIN);
  if (s4 != lastSlotsState[3]) { lastSlotsState[3] = s4; slotChanged = true; }
  digitalWrite(SLOT4_LED_PIN, s4 == LOW ? LOW : HIGH);

  if (slotChanged) {
    updateSlots();
  }
  
  delay(50);
}

void updateSlots() {
  availableSlots = 0;
  if (lastSlotsState[0] == HIGH) availableSlots++;
  if (lastSlotsState[1] == HIGH) availableSlots++;
  if (lastSlotsState[2] == HIGH) availableSlots++;
  if (lastSlotsState[3] == HIGH) availableSlots++;
  
  Serial.print("SLOTS:");
  Serial.println(availableSlots);
}
