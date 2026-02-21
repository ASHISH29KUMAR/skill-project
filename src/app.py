from flask import Flask, jsonify
import joblib
import numpy as np
import os
import psutil
import csv
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
import threading
import time

# ==============================
# Create Flask App
# ==============================

app = Flask(__name__)

# ==============================
# Background CPU Sampler (Non-Blocking)
# ==============================

latest_cpu = 0.0

def cpu_sampler():
    global latest_cpu
    while True:
        cpu_per_core = psutil.cpu_percent(interval=1, percpu=True)
        latest_cpu = round(sum(cpu_per_core) / len(cpu_per_core), 1)

# Start sampler thread
threading.Thread(target=cpu_sampler, daemon=True).start()

# ==============================
# Load Model
# ==============================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "..", "data", "db_guardian_model.pkl")
model = joblib.load(model_path)

window_size = 10
threshold = 0.3
rolling_window = []

print("Model loaded successfully")

# ==============================
# Logging Setup
# ==============================

logs_dir = os.path.join(BASE_DIR, "..", "logs")
os.makedirs(logs_dir, exist_ok=True)

log_file = os.path.join(logs_dir, "monitoring_log.csv")

if not os.path.exists(log_file) or os.path.getsize(log_file) == 0:
    with open(log_file, mode="w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "cpu", "memory", "disk", "risk_score", "status"])

# ==============================
# Email Configuration
# ==============================

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")

last_email_time = None
EMAIL_COOLDOWN_MINUTES = 5

def send_alert_email(risk_score, cpu, memory, disk):
    global last_email_time

    if not SENDER_EMAIL or not SENDER_PASSWORD or not RECEIVER_EMAIL:
        return

    if last_email_time and datetime.now() - last_email_time < timedelta(minutes=EMAIL_COOLDOWN_MINUTES):
        return

    subject = "🚨 DB Guardian CRITICAL ALERT"
    body = f"""
High Risk Detected!

Risk Score: {risk_score:.4f}
CPU Usage: {cpu:.2f}%
Memory Usage: {memory:.2f}%
Disk Usage: {disk:.2f}%
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        last_email_time = datetime.now()
        print("Alert email sent!")

    except Exception as e:
        print("Email failed:", e)

# ==============================
# Routes
# ==============================

@app.route("/")
def home():
    return "🚀 DB Guardian AI API is running!"

@app.route("/predict")
def predict():
    global rolling_window, latest_cpu

    try:
        cpu = latest_cpu
        memory = round(psutil.virtual_memory().percent, 1)
        disk = round(psutil.disk_usage(os.path.abspath(os.sep)).percent, 1)

        single_step = [
            cpu,
            memory,
            np.random.uniform(100, 300),
            np.random.uniform(50, 200),
            disk,
            np.random.uniform(50, 200),
            np.random.randint(0, 3),
            np.random.uniform(1, 20)
        ]

        rolling_window.append(single_step)

        if len(rolling_window) > window_size:
            rolling_window.pop(0)

        risk_score = 0.0
        status = "WARMING UP"

        if len(rolling_window) >= window_size:
            input_data = np.array(rolling_window).flatten().reshape(1, -1)

            try:
                risk_score = model.predict_proba(input_data)[0][1]
            except:
                risk_score = 0.0

            status = "CRITICAL" if risk_score >= threshold else "STABLE"

        # Log
        with open(log_file, mode="a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                cpu,
                memory,
                disk,
                risk_score,
                status
            ])

        if status == "CRITICAL":
            send_alert_email(risk_score, cpu, memory, disk)

        return jsonify({
            "cpu": cpu,
            "memory": memory,
            "disk": disk,
            "risk_score": float(risk_score),
            "status": status
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=False)