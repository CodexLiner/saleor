import logging

import graphene
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone

from .....account import otp_utils
from .....account.models import User
from .....account.error_codes import AccountErrorCode
from ....core.doc_category import DOC_CATEGORY_AUTH
from ....core.mutations import BaseMutation
from ....core.types import AccountError

logger = logging.getLogger("saleor.account.otp")


def _is_customer(user):
    """Check if a user is a customer (not staff)."""
    return not user.is_staff


def _create_customer(phone_number: str = None, email: str = None):
    """Create a new customer account with given phone/email."""
    # Generate a unique email if only phone_number is provided
    if not email:
        email = f"phone_{phone_number.replace('+', '').replace('-', '')}@customer.local"

    # Ensure email is unique
    base_email = email
    counter = 1
    while User.objects.filter(email=email).exists():
        name, domain = base_email.split("@")
        email = f"{name}_{counter}@{domain}"
        counter += 1

    user = User.objects.create_user(
        email=email,
        is_staff=False,
        is_active=True,
    )

    if phone_number:
        user.phone_number = phone_number
        user.save(update_fields=["phone_number"])

    logger.info(
        "New customer created: id=%s phone=%s email=%s", user.pk, phone_number, email
    )
    return user


class RequestOTP(BaseMutation):
    class Arguments:
        phone_number = graphene.String(
            required=False, description="Phone number to send OTP to."
        )
        email = graphene.String(
            required=False, description="Email to send OTP to as fallback."
        )

    class Meta:
        description = "Request an OTP for login via phone or email."
        doc_category = DOC_CATEGORY_AUTH
        error_type_class = AccountError
        error_type_field = "account_errors"

    success = graphene.Boolean()

    @classmethod
    def perform_mutation(cls, _root, _info, /, *, phone_number=None, email=None):
        if not phone_number and not email:
            raise ValidationError(
                {
                    "phone_number": ValidationError(
                        "Provide phoneNumber or email.",
                        code=AccountErrorCode.REQUIRED.value,
                    )
                }
            )

        user = None
        if phone_number:
            user = User.objects.filter(phone_number=phone_number).first()
        if not user and email:
            user = User.objects.filter(email=email).first()

        # Create new customer if not found
        if not user:
            user = _create_customer(phone_number=phone_number, email=email)
        # Ensure user is a customer (not staff)
        elif not _is_customer(user):
            raise ValidationError(
                {
                    "phone_number": ValidationError(
                        "OTP authentication is only available for customers.",
                        code=AccountErrorCode.INVALID_CREDENTIALS.value,
                    )
                }
            )

        otp_code = otp_utils.generate_otp()
        user.otp_code = otp_code
        user.otp_created_at = timezone.now()
        user.otp_verified = False
        user.save(update_fields=["otp_code", "otp_created_at", "otp_verified"])

        # Try SMS if phone provided, else email fallback
        if phone_number:
            try:
                otp_utils.send_otp_via_sms(phone_number, otp_code)
                otp_utils.send_otp_via_whatsapp(phone_number, otp_code)
            except Exception:
                # swallow errors for now and fall back to email if available
                if user.email:
                    otp_utils.send_otp_via_email(user.email, otp_code)
        else:
            otp_utils.send_otp_via_email(user.email, otp_code)

        # Log the OTP being issued. Only log the actual code in DEBUG to avoid
        # leaking secrets in production logs.
        if getattr(settings, "DEBUG", False):
            logger.info(
                "OTP generated for user id=%s phone=%s email=%s otp=%s",
                user.pk,
                phone_number,
                user.email,
                otp_code,
            )

        return cls(errors=[], success=True)
