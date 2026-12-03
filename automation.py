import smtplib
from email.message import EmailMessage
<!---->
from config import get_setting
<!---->

def send_lead_notification(
    name: str,
    email: str,
    phone: str,
    interest: str,
    message: str,
) -> tuple[bool, str]:
    """Send an email notification if SMTP settings are configured."""
    smtp_host = get_setting("SMTP_HOST")
    smtp_user = get_setting("SMTP_USER")
    smtp_password = get_setting("SMTP_PASSWORD")
    recipient = get_setting("NOTIFY_EMAIL")
<!---->
    if not all([smtp_host, smtp_user, smtp_password, recipient]):
        return False, "Lead saved. Email notification is not configured."
<!---->
    try:
        smtp_port = int(get_setting("SMTP_PORT", "465"))
<!---->
        email_message = EmailMessage()
        email_message["Subject"] = f"New assessment enquiry: {name}"
        email_message["From"] = smtp_user
        email_message["To"] = recipient
<!---->
        email_message.set_content(
            f"""A new enquiry was submitted.
<!---->
Name: {name}
Email: {email}
Phone: {phone or "Not provided"}
Interest: {interest or "Not provided"}
Message: {message or "Not provided"}
"""
        )
<!---->
        if smtp_port == 465:
            with smtplib.SMTP_SSL(
                smtp_host,
                smtp_port,
                timeout=20,
            ) as server:
                server.login(smtp_user, smtp_password)
                server.send_message(email_message)
        else:
            with smtplib.SMTP(
                smtp_host,
                smtp_port,
                timeout=20,
            ) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(email_message)
<!---->
        return True, "Lead saved and email notification sent."
<!---->
    except Exception:
        return False, "Lead saved, but the email notification could not be sent."
