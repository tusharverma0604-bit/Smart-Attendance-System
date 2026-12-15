# Smart Attendance System (Arduino Uno + RC522)

A local web application with Admin, Teacher and Student logins. A registered student taps an RFID card; Arduino reads the UID and sends it over USB serial. The Python app matches the UID and marks attendance automatically. **Students do not type or enter their UID when marking attendance.**

## 1. Hardware wiring

Use an Arduino Uno, RC522 RFID module, I2C 16x2 LCD, buzzer and breadboard.

### RC522 → Arduino Uno (SPI)
| RC522 pin | Arduino Uno |
|---|---|
| SDA / SS | D10 |
| SCK | D13 |
| MOSI | D11 |
| MISO | D12 |
| IRQ | Not connected |
| GND | GND |
| RST | D9 |
| 3.3V | 3.3V ONLY |

**Important:** RC522 is a 3.3V module. Never connect its VCC to 5V.

### I2C LCD → Arduino Uno
| LCD pin | Arduino Uno |
|---|---|
| GND | GND |
| VCC | 5V (for a typical I2C LCD backpack) |
| SDA | A4 |
| SCL | A5 |

### Buzzer
- Buzzer positive (+) → D3
- Buzzer negative (-) → GND

All grounds must be common. Check the pin labels on your actual modules before powering.

## 2. Install Arduino libraries
In Arduino IDE → Library Manager, install:
- MFRC522 by GithubCommunity / Miguel Balboa
- LiquidCrystal_I2C (a compatible library)

Select **Arduino Uno**, choose the correct COM port, then upload `arduino/SmartAttendance_RFID.ino`.

If the LCD is blank, try changing `LiquidCrystal_I2C lcd(0x27, 16, 2)` to address `0x3F` and upload again.

## 3. Start the web app on Windows
1. Install Python 3.10+.
2. Close Arduino Serial Monitor (the Python app needs the serial port).
3. Extract this ZIP.
4. Double-click `run_windows.bat`.
5. Open `http://127.0.0.1:5000` in your browser.

If Arduino auto-detection does not work, open `run_windows.bat`, remove `REM` from `set ARDUINO_PORT=COM5`, and replace `COM5` with the port shown in Arduino IDE → Tools → Port.

## 4. Demo logins
- Admin: `admin` / `admin123`
- Teacher: `teacher` / `teacher123`
- Student: `student` / `student123`

Change demo passwords before using this outside a classroom demo. This is a local prototype; it is not hardened for public internet deployment.

## 5. Enroll student cards (no UID typing)
1. Login as admin.
2. Create a student account.
3. In Users & RFID enrollment, click **Scan Card** beside that student.
4. Within 90 seconds, tap the student's RFID card on RC522.
5. The app links the card automatically. The UID is not typed manually.
6. The student can now login to see their own attendance history. To mark attendance, they only tap their linked card.

Teacher accounts can view recent attendance. Admin can create accounts and enroll cards. One attendance entry per student per calendar day is allowed.

## 6. Troubleshooting
- **No serial connection:** use a data-capable USB cable; check COM port; close Arduino Serial Monitor; verify baud rate is 9600.
- **No UID in app:** upload the sketch; check RC522 SPI wiring and 3.3V power.
- **LCD blank:** check SDA=A4, SCL=A5, contrast, and try I2C address 0x3F.
- **Attendance says unknown card:** admin must start Scan Card enrollment for that student, then tap the card.
- **Duplicate attendance:** the app intentionally allows only one mark per student per day.

## 7. How the automatic flow works
RFID card → RC522 reads UID → Arduino sends UID through USB serial → Flask app receives it → database finds the student → today's attendance is saved → dashboard shows the record.

The browser does not ask for UID input. USB serial communication is handled by the Python app running on the same laptop as the Arduino.
