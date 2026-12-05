import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv


def send_support_email(
    user_email: str,
    question: str,
    system_info: dict,
    ai_response: str,
    ai_source: str,
):
    load_dotenv(override=True)

    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    recipient = os.getenv("SUPPORT_EMAIL_TO")

    missing = [
        name for name, value in {
            "SMTP_USERNAME": smtp_username,
            "SMTP_PASSWORD": smtp_password,
            "SUPPORT_EMAIL_TO": recipient,
        }.items()
        if not value
    ]

    if missing:
        raise RuntimeError(
            "Email configuration is incomplete: " + ", ".join(missing)
        )

    safe_info = {
        key: value
        for key, value in system_info.items()
        if key.lower() not in {
            "authorization", "token", "access_token",
            "password", "secret", "api_key"
        }
    }

    email = EmailMessage()
    email["Subject"] = "Priya Mentor AI - Student Query"
    email["From"] = smtp_username
    email["To"] = recipient

    email.set_content(
        f"""
Priya Mentor AI - Student Query Notification

Student email: {user_email}

Question:
{question}

AI response:
{ai_response}

AI source:
{ai_source}

Learning and device context:
{safe_info}
"""
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
        server.starttls()
        server.login(smtp_username, smtp_password)
        server.send_message(email)

    return True
