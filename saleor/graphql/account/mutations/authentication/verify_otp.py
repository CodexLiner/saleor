import graphene
from django.core.exceptions import ValidationError

from .....account import otp_utils
from .....account.models import User
from .....account.error_codes import AccountErrorCode
from .....core.jwt import create_access_token, create_refresh_token
from ....core.doc_category import DOC_CATEGORY_AUTH
from ....core.mutations import BaseMutation
from ....core.types import AccountError
from ...types import User as UserType
from .utils import _get_new_csrf_token, update_user_last_login_if_required


def _is_customer(user):
    """Check if a user is a customer (not staff)."""
    return not user.is_staff


class VerifyOTP(BaseMutation):
    class Arguments:
        phone_number = graphene.String(
            required=True, description="Phone number of the user"
        )
        otp_code = graphene.String(required=True, description="6-digit OTP code")
        audience = graphene.String(
            required=False, description="Optional custom audience for JWT tokens"
        )

    class Meta:
        description = "Verify OTP code and return JWT tokens."
        doc_category = DOC_CATEGORY_AUTH
        error_type_class = AccountError
        error_type_field = "account_errors"

    token = graphene.String()
    refresh_token = graphene.String()
    csrf_token = graphene.String()
    user = graphene.Field(UserType)

    @classmethod
    def perform_mutation(cls, _root, info, /, *, phone_number, otp_code, audience=None):
        user = User.objects.filter(phone_number=phone_number).first()
        if not user:
            raise ValidationError(
                {
                    "phone_number": ValidationError(
                        "Invalid credentials.",
                        code=AccountErrorCode.INVALID_CREDENTIALS.value,
                    )
                }
            )

        # Ensure user is a customer (not staff)
        if not _is_customer(user):
            raise ValidationError(
                {
                    "phone_number": ValidationError(
                        "OTP authentication is only available for customers.",
                        code=AccountErrorCode.INVALID_CREDENTIALS.value,
                    )
                }
            )

        # Basic checks
        if not user.is_active:
            raise ValidationError(
                {
                    "phone_number": ValidationError(
                        "Account inactive.",
                        code=AccountErrorCode.INACTIVE.value,
                    )
                }
            )

        # Validate OTP code and expiry
        if not user.otp_code or user.otp_code != otp_code:
            raise ValidationError(
                {
                    "otp_code": ValidationError(
                        "Invalid OTP code.",
                        code=AccountErrorCode.INVALID_CREDENTIALS.value,
                    )
                }
            )

        if not otp_utils.is_otp_valid(user.otp_code, user.otp_created_at):
            raise ValidationError(
                {
                    "otp_code": ValidationError(
                        "OTP code expired.",
                        code=AccountErrorCode.INVALID.value,
                    )
                }
            )

        # Success: create tokens and clear OTP
        additional_payload = {}
        csrf_token = _get_new_csrf_token()
        refresh_additional_payload = {"csrfToken": csrf_token}
        if audience:
            additional_payload["aud"] = f"custom:{audience}"
            refresh_additional_payload["aud"] = f"custom:{audience}"

        access_token = create_access_token(user, additional_payload=additional_payload)
        refresh_token = create_refresh_token(
            user, additional_payload=refresh_additional_payload
        )

        setattr(info.context, "refresh_token", refresh_token)
        info.context.user = user
        info.context._cached_user = user
        update_user_last_login_if_required(user)

        # Clear OTP on success
        try:
            otp_utils.clear_otp(user)
        except Exception:
            # swallow clearing errors for now
            pass

        return cls(
            errors=[],
            user=user,
            token=access_token,
            refresh_token=refresh_token,
            csrf_token=csrf_token,
        )
