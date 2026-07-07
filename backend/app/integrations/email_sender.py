"""
Email sender — uses Python's built-in smtplib with Gmail.

To use:
1. Go to your Google Account → Security → 2-Step Verification → App passwords
2. Create an app password for "Mail"
3. Add to your .env:
   GMAIL_USER=your@gmail.com
   GMAIL_APP_PASSWORD=your-16-char-app-password
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings


def send_email(to: str, subject: str, body: str) -> bool:
    """
    Send a real email via Gmail SMTP.
    Falls back to console logging if credentials not configured.
    """
    gmail_user = getattr(settings, "GMAIL_USER", None)
    gmail_pass = getattr(settings, "GMAIL_APP_PASSWORD", None)

    if not gmail_user or not gmail_pass:
        # No credentials — just log it (safe for dev/testing)
        print(f"\n{'='*50}")
        print(f"[EMAIL — not sent, add GMAIL_USER + GMAIL_APP_PASSWORD to .env]")
        print(f"To: {to}")
        print(f"Subject: {subject}")
        print(f"Body:\n{body}")
        print(f"{'='*50}\n")
        return True

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = gmail_user
        msg["To"] = to
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(gmail_user, gmail_pass)
            server.sendmail(gmail_user, to, msg.as_string())

        print(f"[Email sent] To: {to} | Subject: {subject}")
        return True

    except Exception as e:
        print(f"[Email failed] {e}")
        return False
