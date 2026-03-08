from flask import Flask, render_template, request
import sqlite3
from twilio.rest import Client

app = Flask(__name__)

# ------------------------------
# Twilio SMS Configuration
# ------------------------------

account_sid = "YOUR_TWILIO_ACCOUNT_SID"
auth_token = "YOUR_TWILIO_AUTH_TOKEN"
twilio_number = "+YOUR_TWILIO_PHONE_NUMBER"

client = Client(account_sid, auth_token)


# ------------------------------
# Database Setup
# ------------------------------

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        girl_name TEXT,
        parent_phone TEXT,
        school TEXT,
        emergency_contact TEXT
    )
    """)

    conn.commit()
    conn.close()


# ------------------------------
# Home Page
# ------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ------------------------------
# Register Device
# ------------------------------

@app.route("/register", methods=["POST"])
def register():

    name = request.form["girl_name"]
    phone = request.form["parent_phone"]
    school = request.form["school"]
    emergency = request.form["emergency"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO users(girl_name,parent_phone,school,emergency_contact)
    VALUES (?,?,?,?)
    """, (name, phone, school, emergency))

    conn.commit()
    conn.close()

    # Send SMS confirmation
    send_sms(phone, f"SafeBand Registration Successful for {name}")

    return "Registration Successful. SMS sent!"


# ------------------------------
# Send SMS Function
# ------------------------------

def send_sms(phone, message):

    try:

        client.messages.create(
            body=message,
            from_=twilio_number,
            to=phone
        )

    except Exception as e:
        print("SMS error:", e)


# ------------------------------
# Emergency Alert
# ------------------------------

@app.route("/alert/<int:user_id>")
def alert(user_id):

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT parent_phone, girl_name FROM users WHERE id=?", (user_id,))
    user = c.fetchone()

    conn.close()

    if user:

        phone, name = user

        send_sms(
            phone,
            f"⚠ ALERT: Distress detected for {name}. Please check immediately."
        )

        return "Emergency SMS Sent"

    return "User not found"


# ------------------------------
# Run Server
# ------------------------------

if __name__ == "__main__":

    init_db()

    app.run(debug=True)