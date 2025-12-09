import random
import string
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from saleor.whatsapp.services.sender import send_message_otp

from django.conf import settings


def generate_otp(length: int = 6) -> str:
    """Generate a numeric OTP of given length."""
    return "".join(random.choices(string.digits, k=length))


def send_otp_via_sms(phone_number: str, otp_code: str) -> None:
    """Placeholder to send OTP via SMS. For local testing this prints to console.

    Replace this with an integration for Twilio, AWS SNS, etc.
    """
    # In production, integrate with SMS provider here.
    print(f"[OTP SMS] To: {phone_number} OTP: {otp_code}")

import logging

logger = logging.getLogger(__name__)

def send_otp_via_whatsapp(phone_number: str, otp_code: str) -> None:
    cleaned_phone = phone_number.replace("+", "").replace(" ", "")
    message = f"Your verification code is: *{otp_code}*. It expires in 10 minutes."
    send_message_otp(cleaned_phone, message)

def send_otp_via_email(email: str, otp_code: str) -> None:
    """Sends OTP to email as a fallback for local testing."""
    subject = getattr(settings, "OTP_EMAIL_SUBJECT", "Your verification code")
    message = getattr(
        settings,
        "OTP_EMAIL_TEMPLATE",
        f"Your verification code is: {otp_code}. It expires in 10 minutes.",
    )
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", None)
    try:
        send_mail(subject, message, from_email, [email])
    except Exception:
        # If email sending fails in local/dev, fall back to printing
        print(f"[OTP Email] To: {email} OTP: {otp_code}")


def is_otp_valid(otp_code: str, otp_created_at, expiry_minutes: int = 10) -> bool:
    """Return True if given otp_code is still valid based on creation time."""
    if not otp_created_at:
        return False
    if timezone.now() - otp_created_at > timedelta(minutes=expiry_minutes):
        return False
    return True


def clear_otp(user) -> None:
    """Clear OTP fields on the user after successful verification."""
    user.otp_code = ""
    user.otp_created_at = None
    user.otp_verified = True
    user.save(update_fields=["otp_code", "otp_created_at", "otp_verified"]) 
