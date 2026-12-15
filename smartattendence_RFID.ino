#include <Wire.h>
#include <SPI.h>
#include <MFRC522.h>
#include <LiquidCrystal_I2C.h>

#define SS_PIN 10
#define RST_PIN 9
#define BUZZER_PIN 3

// RFID RC522
MFRC522 rfid(SS_PIN, RST_PIN);

// LCD I2C address: 0x27
LiquidCrystal_I2C lcd(0x27, 16, 2);

// Ready screen
void showReadyScreen() {
  lcd.clear();

  lcd.setCursor(0, 0);
  lcd.print("SMART ATTENDANCE");

  lcd.setCursor(0, 1);
  lcd.print("Scan your card");
}

// Card detection screen
void showCardScreen(String uid) {
  lcd.clear();

  lcd.setCursor(0, 0);
  lcd.print("Card detected:");

  lcd.setCursor(0, 1);
  lcd.print(uid.substring(0, 16));
}

void setup() {

  // Serial communication with Python
  Serial.begin(9600);

  // Initialize I2C
  Wire.begin();

  // Initialize LCD
  lcd.init();
  lcd.backlight();
  lcd.clear();

  // Initialize RFID
  SPI.begin();
  rfid.PCD_Init();

  // Initialize buzzer
  pinMode(BUZZER_PIN, OUTPUT);

  // Display ready message
  showReadyScreen();

  Serial.println("READY");
}

void loop() {

  // Check for new RFID card
  if (!rfid.PICC_IsNewCardPresent()) {
    return;
  }

  // Read RFID card
  if (!rfid.PICC_ReadCardSerial()) {
    return;
  }

  // Read card UID
  String uid = "";

  for (byte i = 0; i < rfid.uid.size; i++) {

    if (rfid.uid.uidByte[i] < 0x10) {
      uid += "0";
    }

    uid += String(rfid.uid.uidByte[i], HEX);
  }

  // Convert UID to uppercase
  uid.toUpperCase();

  // Send UID to Python attendance application
  Serial.println(uid);

  // Display card UID on LCD
  showCardScreen(uid);

  // Buzzer beep
  tone(BUZZER_PIN, 1800, 180);

  // Stop RFID communication
  rfid.PICC_HaltA();
  rfid.PCD_StopCrypto1();

  // Keep UID visible for 2 seconds
  delay(2000);

  // Return to ready screen
  showReadyScreen();
}
