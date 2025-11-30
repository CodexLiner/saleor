from unittest.mock import patch

import pytest
from django.utils import timezone
from graphene.test import Client

from .... import schema
from .....account.models import User


MUTATION_REQUEST_OTP = """
    mutation requestOTP($phoneNumber: String, $email: String) {
        requestOTP(phoneNumber: $phoneNumber, email: $email) {
            success
            errors {
                field
                code
                message
            }
        }
    }
"""

MUTATION_VERIFY_OTP = """
    mutation verifyOTP($phoneNumber: String!, $otpCode: String!) {
        verifyOTP(phoneNumber: $phoneNumber, otpCode: $otpCode) {
            token
            refreshToken
            csrfToken
            user {
                id
                email
                firstName
                lastName
                phoneNumber
            }
            errors {
                field
                code
                message
            }
        }
    }
"""


@pytest.mark.django_db
class TestRequestOTP:
    """Test RequestOTP mutation."""

    def test_request_otp_with_phone_number_creates_new_customer(self):
        """Test that requesting OTP with new phone number creates a customer."""
        phone_number = "+1234567890"

        # Verify customer doesn't exist
        assert not User.objects.filter(phone_number=phone_number).exists()

        client = Client(schema.schema)
        variables = {"phoneNumber": phone_number}

        with patch("saleor.account.otp_utils.send_otp_via_sms"):
            result = client.execute(MUTATION_REQUEST_OTP, variables=variables)

        # Should succeed
        assert not result.get("errors")
        data = result["data"]["requestOTP"]
        assert data["success"] is True
        assert data["errors"] == []

        # Customer should now exist
        user = User.objects.get(phone_number=phone_number)
        assert user.is_staff is False
        assert user.is_active is True
        assert user.otp_code

    def test_request_otp_with_email_creates_new_customer(self):
        """Test that requesting OTP with email creates a customer."""
        email = "newcustomer@example.com"

        # Verify customer doesn't exist
        assert not User.objects.filter(email=email).exists()

        client = Client(schema.schema)
        variables = {"email": email}

        with patch("saleor.account.otp_utils.send_otp_via_email"):
            result = client.execute(MUTATION_REQUEST_OTP, variables=variables)

        # Should succeed
        assert not result.get("errors")
        data = result["data"]["requestOTP"]
        assert data["success"] is True

        # Customer should now exist
        user = User.objects.get(email=email)
        assert user.is_staff is False

    def test_request_otp_with_existing_customer(self):
        """Test requesting OTP for existing customer."""
        customer = User.objects.create_user(
            email="customer@example.com",
            is_staff=False,
        )
        customer.phone_number = "+1111111111"
        customer.save()

        client = Client(schema.schema)
        variables = {"phoneNumber": "+1111111111"}

        with patch("saleor.account.otp_utils.send_otp_via_sms"):
            result = client.execute(MUTATION_REQUEST_OTP, variables=variables)

        # Should succeed
        assert not result.get("errors")
        data = result["data"]["requestOTP"]
        assert data["success"] is True

    def test_request_otp_staff_user_blocked(self):
        """Test that staff users cannot use OTP login."""
        staff_user = User.objects.create_user(
            email="staff@example.com",
            is_staff=True,
        )
        staff_user.phone_number = "+2222222222"
        staff_user.save()

        client = Client(schema.schema)
        variables = {"phoneNumber": "+2222222222"}

        result = client.execute(MUTATION_REQUEST_OTP, variables=variables)

        # Should fail with error
        assert not result.get("errors")
        data = result["data"]["requestOTP"]
        assert data["success"] is False
        assert len(data["errors"]) > 0
        assert "customers" in data["errors"][0]["message"].lower()

    def test_request_otp_no_phone_or_email_fails(self):
        """Test that request fails when neither phone nor email provided."""
        client = Client(schema.schema)
        variables = {}

        result = client.execute(MUTATION_REQUEST_OTP, variables=variables)

        # Should fail
        assert not result.get("errors")
        data = result["data"]["requestOTP"]
        assert data["success"] is False
        assert len(data["errors"]) > 0

    def test_request_otp_sets_otp_fields(self):
        """Test that OTP code and timestamp are set."""
        phone_number = "+3333333333"

        client = Client(schema.schema)
        variables = {"phoneNumber": phone_number}

        with patch("saleor.account.otp_utils.send_otp_via_sms"):
            result = client.execute(MUTATION_REQUEST_OTP, variables=variables)

        user = User.objects.get(phone_number=phone_number)
        assert user.otp_code
        assert len(user.otp_code) == 6
        assert user.otp_code.isdigit()
        assert user.otp_created_at is not None


@pytest.mark.django_db
class TestVerifyOTP:
    """Test VerifyOTP mutation."""

    def test_verify_otp_successful(self):
        """Test successful OTP verification."""
        phone_number = "+4444444444"
        otp_code = "123456"

        customer = User.objects.create_user(
            email="customer@example.com",
            is_staff=False,
        )
        customer.phone_number = phone_number
        customer.otp_code = otp_code
        customer.otp_created_at = timezone.now()
        customer.save()

        client = Client(schema.schema)
        variables = {"phoneNumber": phone_number, "otpCode": otp_code}

        result = client.execute(MUTATION_VERIFY_OTP, variables=variables)

        # Should succeed
        assert not result.get("errors")
        data = result["data"]["verifyOTP"]
        assert data["token"]
        assert data["refreshToken"]
        assert data["csrfToken"]
        assert data["user"]["id"]
        assert data["errors"] == []

        # OTP should be cleared
        customer.refresh_from_db()
        assert customer.otp_code == ""
        assert customer.otp_created_at is None

    def test_verify_otp_invalid_phone(self):
        """Test verification fails with invalid phone number."""
        client = Client(schema.schema)
        variables = {"phoneNumber": "+9999999999", "otpCode": "123456"}

        result = client.execute(MUTATION_VERIFY_OTP, variables=variables)

        # Should fail
        assert not result.get("errors")
        data = result["data"]["verifyOTP"]
        assert data["token"] is None
        assert len(data["errors"]) > 0
        assert "Invalid credentials" in data["errors"][0]["message"]

    def test_verify_otp_invalid_code(self):
        """Test verification fails with wrong OTP code."""
        phone_number = "+5555555555"

        customer = User.objects.create_user(
            email="customer@example.com",
            is_staff=False,
        )
        customer.phone_number = phone_number
        customer.otp_code = "123456"
        customer.otp_created_at = timezone.now()
        customer.save()

        client = Client(schema.schema)
        variables = {"phoneNumber": phone_number, "otpCode": "999999"}

        result = client.execute(MUTATION_VERIFY_OTP, variables=variables)

        # Should fail
        assert not result.get("errors")
        data = result["data"]["verifyOTP"]
        assert data["token"] is None
        assert len(data["errors"]) > 0
        assert "Invalid OTP" in data["errors"][0]["message"]

    def test_verify_otp_expired(self):
        """Test verification fails with expired OTP."""
        phone_number = "+6666666666"

        customer = User.objects.create_user(
            email="customer@example.com",
            is_staff=False,
        )
        customer.phone_number = phone_number
        customer.otp_code = "123456"
        # Create OTP 15 minutes ago (default expiry is 10 minutes)
        customer.otp_created_at = timezone.now() - timezone.timedelta(minutes=15)
        customer.save()

        client = Client(schema.schema)
        variables = {"phoneNumber": phone_number, "otpCode": "123456"}

        result = client.execute(MUTATION_VERIFY_OTP, variables=variables)

        # Should fail
        assert not result.get("errors")
        data = result["data"]["verifyOTP"]
        assert data["token"] is None
        assert len(data["errors"]) > 0
        assert "expired" in data["errors"][0]["message"].lower()

    def test_verify_otp_staff_user_blocked(self):
        """Test that staff users cannot verify OTP."""
        phone_number = "+7777777777"
        otp_code = "123456"

        staff_user = User.objects.create_user(
            email="staff@example.com",
            is_staff=True,
        )
        staff_user.phone_number = phone_number
        staff_user.otp_code = otp_code
        staff_user.otp_created_at = timezone.now()
        staff_user.save()

        client = Client(schema.schema)
        variables = {"phoneNumber": phone_number, "otpCode": otp_code}

        result = client.execute(MUTATION_VERIFY_OTP, variables=variables)

        # Should fail
        assert not result.get("errors")
        data = result["data"]["verifyOTP"]
        assert data["token"] is None
        assert len(data["errors"]) > 0
        assert "customers" in data["errors"][0]["message"].lower()

    def test_verify_otp_inactive_user(self):
        """Test verification fails for inactive users."""
        phone_number = "+8888888888"
        otp_code = "123456"

        customer = User.objects.create_user(
            email="customer@example.com",
            is_staff=False,
            is_active=False,
        )
        customer.phone_number = phone_number
        customer.otp_code = otp_code
        customer.otp_created_at = timezone.now()
        customer.save()

        client = Client(schema.schema)
        variables = {"phoneNumber": phone_number, "otpCode": otp_code}

        result = client.execute(MUTATION_VERIFY_OTP, variables=variables)

        # Should fail
        assert not result.get("errors")
        data = result["data"]["verifyOTP"]
        assert data["token"] is None
        assert len(data["errors"]) > 0
        assert "inactive" in data["errors"][0]["message"].lower()

    def test_verify_otp_with_custom_audience(self):
        """Test OTP verification with custom audience."""
        phone_number = "+1010101010"
        otp_code = "123456"

        customer = User.objects.create_user(
            email="customer@example.com",
            is_staff=False,
        )
        customer.phone_number = phone_number
        customer.otp_code = otp_code
        customer.otp_created_at = timezone.now()
        customer.save()

        client = Client(schema.schema)
        mutation = """
            mutation verifyOTP($phoneNumber: String!, $otpCode: String!, $audience: String) {
                verifyOTP(phoneNumber: $phoneNumber, otpCode: $otpCode, audience: $audience) {
                    token
                    refreshToken
                    csrfToken
                    user {
                        id
                        email
                    }
                    errors {
                        field
                        code
                        message
                    }
                }
            }
        """
        variables = {
            "phoneNumber": phone_number,
            "otpCode": otp_code,
            "audience": "custom_app",
        }

        result = client.execute(mutation, variables=variables)

        # Should succeed
        assert not result.get("errors")
        data = result["data"]["verifyOTP"]
        assert data["token"]
        assert data["errors"] == []


@pytest.mark.django_db
class TestOTPIntegration:
    """Integration tests for OTP flow."""

    def test_full_otp_flow_new_customer(self):
        """Test complete OTP flow for new customer."""
        phone_number = "+1111112222"

        # Step 1: Request OTP for new customer
        client = Client(schema.schema)
        with patch("saleor.account.otp_utils.send_otp_via_sms"):
            result = client.execute(
                MUTATION_REQUEST_OTP, variables={"phoneNumber": phone_number}
            )

        assert result["data"]["requestOTP"]["success"] is True

        # Get the OTP code that was generated
        user = User.objects.get(phone_number=phone_number)
        otp_code = user.otp_code
        assert otp_code

        # Step 2: Verify OTP
        result = client.execute(
            MUTATION_VERIFY_OTP,
            variables={"phoneNumber": phone_number, "otpCode": otp_code},
        )

        assert not result.get("errors")
        data = result["data"]["verifyOTP"]
        assert data["token"]
        assert data["user"]["email"] == user.email

        # OTP should be cleared
        user.refresh_from_db()
        assert user.otp_code == ""

    def test_otp_flow_existing_customer(self):
        """Test complete OTP flow for existing customer."""
        # Create existing customer
        customer = User.objects.create_user(
            email="existing@example.com",
            is_staff=False,
        )
        phone_number = "+2222223333"
        customer.phone_number = phone_number
        customer.save()

        # Step 1: Request OTP
        client = Client(schema.schema)
        with patch("saleor.account.otp_utils.send_otp_via_sms"):
            result = client.execute(
                MUTATION_REQUEST_OTP, variables={"phoneNumber": phone_number}
            )

        assert result["data"]["requestOTP"]["success"] is True

        # Get the OTP code
        customer.refresh_from_db()
        otp_code = customer.otp_code

        # Step 2: Verify OTP
        result = client.execute(
            MUTATION_VERIFY_OTP,
            variables={"phoneNumber": phone_number, "otpCode": otp_code},
        )

        data = result["data"]["verifyOTP"]
        assert data["token"]
        assert data["user"]["email"] == "existing@example.com"
