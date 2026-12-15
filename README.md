# Smart-Attendance-System
RFID Based Smart Attendance System using Arduino, RC522 and LCD
🎓 Smart Attendance System Using RFID & Arduino

An automated Smart Attendance System built using Arduino Uno, RC522 RFID Module, Python Flask, SQLite, and HTML/CSS.

The system allows students to mark their attendance simply by scanning their RFID cards. The Arduino reads the card's unique ID (UID) and sends it to the Python application through USB serial communication. The application verifies the registered student and automatically records attendance in the database.

🚀 Features

- RFID-Based Attendance: Students can mark attendance by scanning their RFID cards.
- Automatic UID Detection: No need to manually enter RFID numbers.
- Admin Dashboard: Create student and teacher accounts and enroll RFID cards.
- Teacher Dashboard: View recent attendance records.
- Student Dashboard: View personal attendance history.
- LCD Display: Displays system status and scanned card UID.
- Buzzer Alert: Provides sound feedback when a card is scanned.
- SQLite Database: Stores user details and attendance records.
- Duplicate Prevention: Only one attendance entry per student per day.
- Serial Communication: Connects Arduino with the Python application.

🛠️ Technologies Used

Technology| Purpose
Arduino Uno| Hardware controller
RC522 RFID| Card scanning
Python| Backend programming
Flask| Web application framework
SQLite| Database
HTML5| Web page structure
CSS3| User interface design
JavaScript| Frontend functionality
PySerial| Arduino-Python communication

🔌 Hardware Requirements

- Arduino Uno
- RC522 RFID Reader
- RFID Cards or Tags
- 16x2 I2C LCD Display
- Buzzer
- Breadboard
- Jumper Wires
- USB Cable

📌 Circuit Connections

RC522 RFID Module → Arduino Uno

RC522 Pin| Arduino Pin
SDA / SS| D10
SCK| D13
MOSI| D11
MISO| D12
RST| D9
GND| GND
3.3V| 3.3V

Important: Never connect the RC522 module to 5V. It requires 3.3V power.

I2C LCD → Arduino Uno

LCD Pin| Arduino Pin
VCC| 5V
GND| GND
SDA| A4
SCL| A5

Buzzer → Arduino Uno

Buzzer Pin| Arduino Pin
Positive (+)| D3
Negative (-)| GND

📂 Project Structure

Smart-Attendance-System/
│
├── app.py
├── requirements.txt
├── run_windows.bat
├── README.md
├── index.html
│
├── arduino/
│   └── SmartAttendance_RFID.ino
│
├── static/
│   └── style.css
│
└── templates/
    ├── admin.html
    ├── base.html
    ├── login.html
    ├── index.html
    └── dashboard.html

⚙️ Installation & Setup

Step 1: Install Requirements

Install the following software:

- Python 3.10 or later
- Arduino IDE
- Git (optional)

Step 2: Install Arduino Libraries

Open Arduino IDE → Library Manager and install:

1. MFRC522
2. LiquidCrystal_I2C

Step 3: Upload Arduino Code

1. Connect Arduino Uno to your computer.
2. Open "arduino/SmartAttendance_RFID.ino".
3. Select Arduino Uno.
4. Select the correct COM port.
5. Upload the code.

Step 4: Run the Python Application

Extract the project ZIP file and open its folder.

On Windows, double-click:

"run_windows.bat"

Alternatively, open a terminal in the project folder and execute:

pip install -r requirements.txt
python app.py

Step 5: Open the Web Application

Open your browser and visit:

http://127.0.0.1:5000

Note: Close Arduino Serial Monitor before running the Python application because both applications cannot normally use the same serial port simultaneously.

🔐 Demo Login Credentials

Role| Username| Password
Admin| admin| admin123
Teacher| teacher| teacher123
Student| student| student123

Change demo passwords before using the application beyond a classroom demonstration.

🔄 Working Process

1. Admin creates a student account.
2. Admin selects the Scan Card option.
3. Student scans their RFID card.
4. RC522 reads the unique card ID.
5. Arduino sends the UID to Python through USB serial communication.
6. Flask application checks the UID in the SQLite database.
7. If the card is registered, attendance is automatically recorded.
8. Student and teacher dashboards display attendance information.

🎯 Project Objective

The main objective of this project is to automate the traditional attendance process using RFID technology. It reduces manual work, saves classroom time, and provides an organized way to manage student attendance.

🔮 Future Improvements

- Cloud-based database integration.
- Attendance reports in PDF and Excel format.
- Email or SMS notifications.
- Face recognition integration.
- Attendance analytics and graphical reports.
- Mobile application integration.

👨‍💻 Project Type

Academic Project | IoT | Web Development | Python | RFID-Based Automation

---

Developed as a Smart Attendance Automation Project.