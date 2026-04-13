import smtplib
from email.mime.text import MIMEText
from datetime import datetime


def send_email_alert(device):
    sender = "nilayks203@gmail.com"
    password = "zjxr mimr qpnz yyvp"
    receiver = "xa21nilay@gmail.com"

    # If creds not found, skip sending
    if not sender or not password:
        print("⚠️ Email credentials not set. Skipping email alert.")
        return False

    subject = "🚨 Unauthorized Device Detected"
    body = (
        f"An unauthorized device was detected on your network.\n\n"
        f"IP Address : {device.get('ip')}\n"
        f"MAC Address: {device.get('mac')}\n"
        f"Detected at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        f"Please verify this device immediately."
    )

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = receiver

    try:
        # Gmail SMTP — using SSL
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.send_message(msg)

        print("📧 Alert email sent successfully!")
        return True

    except Exception as e:
        print("❌ Failed to send email:", e)
        return False
