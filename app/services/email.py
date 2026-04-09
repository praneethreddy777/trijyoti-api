import emails
from emails.template import JinjaTemplate
from app.core.config import settings
import logging

def send_reset_password_email(email_to: str, reset_token: str) -> bool:
    """Sends a real password reset email to the user."""
    
    if not settings.SMTP_HOST or not settings.SMTP_USER:
        logging.warning("SMTP credentials not set. Email not sent.")
        return False

    project_name = settings.APP_NAME
    reset_link = f"{settings.APP_URL}/reset-password?token={reset_token}"
    
    # Clean, professional HTML email template
    html_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <h2>Password Reset Request</h2>
        <p>You recently requested to reset your password for your {project_name} account.</p>
        <p>Click the button below to reset it. This link is valid for 1 hour.</p>
        <a href="{reset_link}" style="display: inline-block; padding: 10px 20px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px;">Reset Password</a>
        <p style="margin-top: 20px; font-size: 12px; color: #666;">If you did not request a password reset, please ignore this email.</p>
    </div>
    """

    message = emails.html(
        html=html_content,
        subject=f"{project_name} - Password Reset",
        mail_from=(settings.EMAILS_FROM_NAME, settings.EMAILS_FROM_EMAIL)
    )

    response = message.send(
        to=email_to,
        smtp={
            "host": settings.SMTP_HOST,
            "port": settings.SMTP_PORT,
            "tls": True,
            "user": settings.SMTP_USER,
            "password": settings.SMTP_PASSWORD,
        }
    )
    
    return response.status_code == 250