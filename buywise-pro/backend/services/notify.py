import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()


def send_email(to, subject, body):
    """Returns True if sent. Does nothing until SMTP_USER and SMTP_PASSWORD are in .env."""
    user, password = os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD")
    if not (user and password):
        return False

    message = EmailMessage()
    message["Subject"] = " ".join(str(subject).split())[:150]
    message["From"] = user
    message["To"] = to
    message.set_content(str(body)[:5000])

    try:
        with smtplib.SMTP_SSL(os.getenv("SMTP_HOST", "smtp.gmail.com"), 465, timeout=15) as server:
            server.login(user, password)
            server.send_message(message)
        return True
    except Exception as error:
        print("[Email] Could not send:", error)
        return False


def send_alert_email(to, name, price, target):
    return send_email(to, f"BuyWise price alert: {name}",
                    f"{name} is now Rs. {price:,.0f} (your target: Rs. {target:,.0f}).")
