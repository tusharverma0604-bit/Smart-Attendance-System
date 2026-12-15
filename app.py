import os, threading, time, sqlite3
from datetime import datetime, date
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

DB = os.getenv("ATTENDANCE_DB", "attendance.db")
SERIAL_PORT = os.getenv("ARDUINO_PORT", "")  # Example: COM5 on Windows
BAUD_RATE = int(os.getenv("ARDUINO_BAUD", "9600"))
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key-before-deployment")
pending_enrollment = {"student_id": None, "started": 0}
serial_status = {"connected": False, "message": "Serial listener not started"}

def db():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
          username TEXT UNIQUE NOT NULL, password TEXT NOT NULL,
          role TEXT NOT NULL CHECK(role IN ('admin','teacher','student')),
          rfid_uid TEXT UNIQUE
        );
        CREATE TABLE IF NOT EXISTS attendance(
          id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER NOT NULL,
          marked_at TEXT NOT NULL, attendance_date TEXT NOT NULL,
          FOREIGN KEY(student_id) REFERENCES users(id)
        );
        """)
        if not c.execute("SELECT id FROM users WHERE username='admin'").fetchone():
            c.execute("INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)",
                      ("Administrator","admin",generate_password_hash("admin123"),"admin"))
        if not c.execute("SELECT id FROM users WHERE username='teacher'").fetchone():
            c.execute("INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)",
                      ("Demo Teacher","teacher",generate_password_hash("teacher123"),"teacher"))
        if not c.execute("SELECT id FROM users WHERE username='student'").fetchone():
            c.execute("INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)",
                      ("Demo Student","student",generate_password_hash("student123"),"student"))

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def role_required(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if session.get("role") not in roles:
                flash("You do not have permission to open that page.", "error")
                return redirect(url_for("dashboard"))
            return fn(*args, **kwargs)
        return wrapped
    return deco

def mark_attendance(uid):
    uid = uid.strip().upper().replace(" ", "")
    if not uid:
        return "Empty card UID"
    with db() as c:
        student = c.execute("SELECT id,name FROM users WHERE rfid_uid=? AND role='student'", (uid,)).fetchone()
        if not student:
            if pending_enrollment["student_id"] and time.time() - pending_enrollment["started"] < 90:
                c.execute("UPDATE users SET rfid_uid=? WHERE id=? AND role='student'",
                          (uid, pending_enrollment["student_id"]))
                name = c.execute("SELECT name FROM users WHERE id=?", (pending_enrollment["student_id"],)).fetchone()["name"]
                pending_enrollment.update(student_id=None, started=0)
                return f"Card linked to {name}"
            return f"Unknown card: {uid}. Admin must enroll this card."
        today = date.today().isoformat()
        exists = c.execute("SELECT id FROM attendance WHERE student_id=? AND attendance_date=?",
                           (student["id"], today)).fetchone()
        if exists:
            return f"{student['name']}: attendance already marked today"
        c.execute("INSERT INTO attendance(student_id,marked_at,attendance_date) VALUES(?,?,?)",
                  (student["id"], datetime.now().strftime("%Y-%m-%d %H:%M:%S"), today))
        return f"Attendance marked: {student['name']}"

def serial_worker():
    global serial_status
    try:
        import serial
        import serial.tools.list_ports
    except ImportError:
        serial_status.update(connected=False, message="pyserial missing. Run: pip install -r requirements.txt")
        return
    while True:
        ports = [SERIAL_PORT] if SERIAL_PORT else [p.device for p in serial.tools.list_ports.comports()]
        if not ports:
            serial_status.update(connected=False, message="Arduino not detected. Check USB cable/COM port.")
            time.sleep(4)
            continue
        connected = False
        for port in ports:
            try:
                with serial.Serial(port, BAUD_RATE, timeout=1) as ser:
                    time.sleep(2)  # Arduino resets when serial opens
                    serial_status.update(connected=True, message=f"Connected: {port}")
                    connected = True
                    while True:
                        line = ser.readline().decode("utf-8", errors="ignore").strip()
                        if line and not line.startswith("READY"):
                            result = mark_attendance(line)
                            print("[RFID]", result)
            except Exception as e:
                serial_status.update(connected=False, message=f"{port}: {e}")
        if not connected:
            serial_status.update(connected=False, message="Waiting for Arduino serial connection...")
            time.sleep(4)

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username, password = request.form.get("username","").strip(), request.form.get("password","")
        with db() as c:
            u = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if u and check_password_hash(u["password"], password):
            session.update(user_id=u["id"], name=u["name"], role=u["role"])
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    role = session["role"]
    with db() as c:
        if role == "student":
            records = c.execute("SELECT marked_at,attendance_date FROM attendance WHERE student_id=? ORDER BY id DESC",
                                (session["user_id"],)).fetchall()
            count = len(records)
        else:
            records = c.execute("""SELECT a.marked_at,a.attendance_date,u.name,u.username
                                   FROM attendance a JOIN users u ON u.id=a.student_id
                                   ORDER BY a.id DESC LIMIT 100""").fetchall()
            count = c.execute("SELECT COUNT(*) FROM attendance WHERE attendance_date=?", (date.today().isoformat(),)).fetchone()[0]
    return render_template("dashboard.html", role=role, records=records, count=count)

@app.route("/admin")
@login_required
@role_required("admin")
def admin():
    with db() as c:
        users = c.execute("SELECT id,name,username,role,rfid_uid FROM users ORDER BY role,name").fetchall()
    return render_template("admin.html", users=users, pending=bool(pending_enrollment["student_id"]))

@app.route("/admin/users", methods=["POST"])
@login_required
@role_required("admin")
def add_user():
    name=request.form.get("name","").strip()
    username=request.form.get("username","").strip()
    password=request.form.get("password","")
    role=request.form.get("role","student")
    if not name or not username or len(password)<6 or role not in ("teacher","student"):
        flash("Enter name, username, password (at least 6 characters), and valid role.", "error")
    else:
        try:
            with db() as c:
                c.execute("INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)",
                          (name,username,generate_password_hash(password),role))
            flash("User created. For students, use Scan Card to link an RFID card.", "success")
        except sqlite3.IntegrityError:
            flash("That username is already in use.", "error")
    return redirect(url_for("admin"))

@app.route("/admin/enroll/<int:student_id>", methods=["POST"])
@login_required
@role_required("admin")
def enroll(student_id):
    with db() as c:
        u=c.execute("SELECT id FROM users WHERE id=? AND role='student'",(student_id,)).fetchone()
    if not u:
        flash("Student not found.", "error")
    else:
        pending_enrollment.update(student_id=student_id, started=time.time())
        flash("Enrollment ready. Scan that student's card on the RFID reader within 90 seconds.", "success")
    return redirect(url_for("admin"))

@app.route("/api/status")
def api_status():
    return jsonify(serial_status=serial_status, enrollment_pending=bool(pending_enrollment["student_id"]))

@app.route("/api/recent")
@login_required
def api_recent():
    with db() as c:
        rows=c.execute("""SELECT u.name,a.marked_at FROM attendance a JOIN users u ON u.id=a.student_id
                          ORDER BY a.id DESC LIMIT 8""").fetchall()
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    init_db()
    threading.Thread(target=serial_worker, daemon=True).start()
    app.run(host="0.0.0.0", port=5000, debug=False)
