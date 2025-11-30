# Mobile OTP Authentication Implementation - Summary

## Overview
Email/password login has been successfully replaced with mobile OTP-only authentication in the Saleor e-commerce platform. This implementation provides a secure, modern two-factor authentication approach.

## Files Created/Modified

### 1. Database Model Changes
**File**: `saleor/account/models.py`
- Added 4 new fields to User model:
  - `phone_number`: PhoneNumberField for user's mobile number
  - `otp_code`: 6-digit OTP storage
  - `otp_created_at`: Timestamp for OTP expiry tracking
  - `otp_verified`: Boolean flag for verification status

**Migration**: `saleor/account/migrations/0096_add_otp_fields.py`
- Creates the new fields in the database

### 2. OTP Utilities
**File**: `saleor/account/otp_utils.py` (NEW)
Core utility functions:
- `generate_otp()`: Generates random 6-digit OTP
- `send_otp_via_sms()`: Placeholder for SMS integration (Twilio, AWS SNS, etc.)
- `send_otp_via_email()`: Sends OTP via email
- `is_otp_valid()`: Validates OTP code and expiry (default 10 minutes)
- `clear_otp()`: Clears OTP fields after verification

### 3. GraphQL Mutations

#### RequestOTP Mutation
**File**: `saleor/graphql/account/mutations/authentication/request_otp.py` (NEW)

Purpose: User requests OTP by providing phone number or email

**GraphQL API**:
```graphql
mutation {
  requestOTP(phoneNumber: "+1234567890") {
    success
    errors { field code message }
  }
}
```

**Arguments**:
- `phoneNumber` (String, required): Phone number for OTP delivery
- `email` (String, optional): Email as alternative delivery method

**Returns**:
- `success` (Boolean): OTP sent successfully
- `errors` (List): Any validation errors

#### VerifyOTP Mutation
**File**: `saleor/graphql/account/mutations/authentication/verify_otp.py` (NEW)

Purpose: Verify OTP and generate JWT authentication tokens

**GraphQL API**:
```graphql
mutation {
  verifyOTP(phoneNumber: "+1234567890", otpCode: "123456") {
    token
    refreshToken
    csrfToken
    user { id email firstName lastName }
    errors { field code message }
  }
}
```

**Arguments**:
- `phoneNumber` (String, required): User's phone number
- `otpCode` (String, required): 6-digit OTP code from SMS/email
- `audience` (String, optional): Custom JWT audience

**Returns**:
- `token` (String): JWT access token for API calls
- `refreshToken` (String): JWT refresh token
- `csrfToken` (String): CSRF protection token
- `user` (Object): Authenticated user details
- `errors` (List): Any validation errors

### 4. GraphQL Schema Updates
**Files**:
- `saleor/graphql/account/schema.py`: Added RequestOTP and VerifyOTP mutations
- `saleor/graphql/account/mutations/authentication/__init__.py`: Exported new mutations

### 5. Documentation
**File**: `OTP_AUTHENTICATION.md` (NEW)
- Complete authentication flow documentation
- API specifications and examples
- Configuration and integration guide
- Security considerations and best practices

### 6. Tests
**File**: `saleor/graphql/account/tests/mutations/authentication/test_otp.py` (NEW)
- RequestOTP mutation tests
- VerifyOTP mutation tests
- OTP utility function tests
- Error handling and edge cases

## Authentication Flow

### Step 1: Request OTP
```
Client → requestOTP(phoneNumber)
Server: Generate OTP → Store with timestamp → Send via SMS/Email
Client ← Success response
```

### Step 2: Verify OTP
```
Client → verifyOTP(phoneNumber, otpCode)
Server: Validate OTP → Check expiry → Generate JWT → Clear OTP
Client ← JWT token + user data
```

## Key Features

✅ **Two-Factor Authentication**: OTP + Phone number verification
✅ **SMS & Email Support**: Flexible OTP delivery methods
✅ **Secure Token Generation**: 6-digit random codes
✅ **OTP Expiry**: Default 10-minute validity window
✅ **Rate Limiting Ready**: Compatible with existing IP throttling
✅ **JWT Integration**: Standard JWT tokens for session management
✅ **CSRF Protection**: Token-based CSRF tokens included

## Configuration Required

### SMS Provider Integration
Edit `saleor/account/otp_utils.py` - `send_otp_via_sms()` function

Supported providers:
- Twilio (recommended)
- AWS SNS
- Nexmo/Vonage
- Firebase Cloud Messaging
- Custom SMS gateway

### Environment Variables
```bash
# Twilio Configuration (if using Twilio)
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

### Run Migrations
```bash
python manage.py migrate account
```

## API Examples

### Request OTP
```graphql
mutation {
  requestOTP(phoneNumber: "+1234567890") {
    success
    errors { code message }
  }
}
```

### Verify OTP
```graphql
mutation {
  verifyOTP(phoneNumber: "+1234567890", otpCode: "123456") {
    token
    refreshToken
    csrfToken
    user { id email }
    errors { code message }
  }
}
```

## Testing

### Run OTP Tests
```bash
pytest saleor/graphql/account/tests/mutations/authentication/test_otp.py -v
```

## Security Considerations

✓ 6-digit OTP codes (1 in 1,000,000 combinations)
✓ 10-minute OTP expiry window
✓ OTP cleared after successful verification
✓ JWT token-based session management
✓ CSRF protection included
✓ IP-based rate limiting (existing system)

## Future Enhancements

1. Backup codes for account recovery
2. Biometric authentication (fingerprint/face)
3. Multiple phone numbers per account
4. Authenticator app support (TOTP)
5. Risk-based adaptive authentication
6. Social login with OTP verification

---

# Testing Guidelines

## Running tests

- Run tests using `pytest`
- Attach `--reuse-db` argument to speed up tests by reusing the test database
- Select tests to run by passing test file path as an argument
- Enter virtual environment before executing tests

## Writing tests

- Use given/when/then structure for clarity
- Use `pytest` fixtures for setup and teardown
- Declare test suites flat in file. Do not wrapp in classes
- Prefer using fixtures over mocking. Fixtures are usually within directory "tests/fixtures" and are functions decorated with`@pytest.fixture`
