# OTP Authentication - Customer Auto-Creation Update

## Overview
Updated the OTP (One-Time Password) authentication system to automatically create new customers when they don't exist, and to ensure OTP login is only available for customers (not staff users).

## Changes Made

### 1. Modified `saleor/graphql/account/mutations/authentication/request_otp.py`

**Added Helper Functions:**
- `_is_customer(user)`: Checks if a user is a customer (i.e., not staff)
- `_create_customer(phone_number, email)`: Creates a new customer account with:
  - Auto-generated unique email if only phone number is provided
  - Email format: `phone_{sanitized_phone_number}@customer.local`
  - Automatic email uniqueness handling with counter suffix
  - Customer is created as non-staff (`is_staff=False`)
  - Customer is created as active (`is_active=True`)

**Updated `perform_mutation` Logic:**
- **Step 1**: Look up existing user by phone number or email
- **Step 2**: If user not found, automatically create new customer
- **Step 3**: If user found but is staff, reject with error message
- **Step 4**: Generate OTP and send via SMS/email as before

**Result**: New customers are seamlessly created on first OTP request

### 2. Modified `saleor/graphql/account/mutations/authentication/verify_otp.py`

**Added Helper Function:**
- `_is_customer(user)`: Checks if a user is a customer (not staff)

**Updated `perform_mutation` Logic:**
- **Step 1**: Find user by phone number
- **Step 2**: **NEW - Verify user is a customer**: Reject if user is staff
- **Step 3**: Check if user is active
- **Step 4**: Validate OTP code and expiry
- **Step 5**: Generate JWT tokens and clear OTP

**Result**: Staff users cannot authenticate via OTP even if they have OTP codes

### 3. Created Comprehensive Tests
**File**: `saleor/graphql/account/tests/mutations/authentication/test_otp.py`

Test Coverage:

#### RequestOTP Tests:
- ✅ Creating new customer with phone number
- ✅ Creating new customer with email
- ✅ Requesting OTP for existing customer
- ✅ Blocking staff users from OTP
- ✅ Validating required fields (phone or email)
- ✅ Verifying OTP fields are set correctly

#### VerifyOTP Tests:
- ✅ Successful OTP verification
- ✅ Rejecting invalid phone number
- ✅ Rejecting invalid OTP code
- ✅ Rejecting expired OTP
- ✅ Blocking staff users from verification
- ✅ Blocking inactive users
- ✅ Supporting custom JWT audience

#### Integration Tests:
- ✅ Full flow: New customer → Request OTP → Verify OTP
- ✅ Full flow: Existing customer → Request OTP → Verify OTP

## Key Features

✅ **Automatic Customer Creation**: No need to pre-register customers
✅ **Unique Email Generation**: Auto-generates unique emails for phone-only signups
✅ **Customer-Only Access**: OTP authentication restricted to non-staff users
✅ **Backward Compatible**: Existing customers continue to work as before
✅ **Security**: Staff users are blocked from OTP login
✅ **Error Handling**: Clear error messages for staff users

## Usage Example

### Request OTP (New Customer Auto-Creation):
```graphql
mutation {
  requestOTP(phoneNumber: "+1234567890") {
    success
    errors { code message }
  }
}
```
**Result**: If customer doesn't exist, a new customer account is automatically created
- Email: `phone_1234567890@customer.local` (or with counter if duplicate)
- is_staff: false
- is_active: true
- OTP code generated and sent via SMS

### Verify OTP (Customer-Only):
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
**Result**: JWT tokens returned if:
- Phone number belongs to a customer (not staff)
- OTP code is valid and not expired
- Customer is active

## Database Impact

No migration required. Uses existing fields:
- `phone_number`: User's phone number (already exists)
- `otp_code`: Generated OTP code
- `otp_created_at`: Timestamp for expiry tracking
- `otp_verified`: Verification status flag

## Error Handling

Staff users attempting OTP login see:
```json
{
  "errors": [{
    "field": "phone_number",
    "code": "INVALID_CREDENTIALS",
    "message": "OTP authentication is only available for customers."
  }]
}
```

## Security Considerations

✓ Staff users cannot use OTP authentication (by design)
✓ Auto-created customers are regular customers (is_staff=False)
✓ OTP codes expire after 10 minutes (default)
✓ OTP is cleared after successful verification
✓ Phone number is required for customer creation
✓ Email uniqueness is enforced

## Testing

Run tests:
```bash
pytest saleor/graphql/account/tests/mutations/authentication/test_otp.py -v
```

## Next Steps (Optional)

1. Configure SMS provider (Twilio, AWS SNS, etc.) in `saleor/account/otp_utils.py`
2. Customize email template via `OTP_EMAIL_TEMPLATE` setting
3. Add rate limiting to prevent OTP spam
4. Implement backup codes for account recovery
5. Add support for multiple phone numbers per customer
