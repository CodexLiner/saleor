# OTP Authentication Examples

## Scenario 1: New Customer Registration with OTP

### Request 1: Request OTP (New Customer Auto-Created)
```graphql
mutation {
  requestOTP(phoneNumber: "+1234567890") {
    success
    errors {
      field
      code
      message
    }
  }
}
```

**Response:**
```json
{
  "data": {
    "requestOTP": {
      "success": true,
      "errors": []
    }
  }
}
```

**What happens:**
- New customer is automatically created (if not exists)
- Email: `phone_1234567890@customer.local`
- Account is marked as customer (`is_staff=false`)
- OTP code generated and sent via SMS

### Request 2: Verify OTP and Get JWT Token
```graphql
mutation {
  verifyOTP(phoneNumber: "+1234567890", otpCode: "123456") {
    token
    refreshToken
    csrfToken
    user {
      id
      email
      phoneNumber
    }
    errors {
      field
      code
      message
    }
  }
}
```

**Response:**
```json
{
  "data": {
    "verifyOTP": {
      "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "csrfToken": "a1b2c3d4e5f6g7h8i9j0",
      "user": {
        "id": "VXNlcjox",
        "email": "phone_1234567890@customer.local",
        "phoneNumber": "+1234567890"
      },
      "errors": []
    }
  }
}
```

**What happens:**
- OTP is validated (must be correct and not expired)
- JWT access token is generated
- Refresh token is generated
- CSRF token is generated
- Customer is logged in
- OTP is cleared from database

---

## Scenario 2: Existing Customer Login

### Request 1: Existing Customer Requests OTP
```graphql
mutation {
  requestOTP(phoneNumber: "+9876543210") {
    success
    errors {
      field
      code
      message
    }
  }
}
```

**Response:**
```json
{
  "data": {
    "requestOTP": {
      "success": true,
      "errors": []
    }
  }
}
```

**What happens:**
- Existing customer is found by phone number
- OTP code generated and sent via SMS
- No new customer created

### Request 2: Verify OTP
Same as Scenario 1, Request 2.

---

## Scenario 3: Email-Based Registration (No Phone)

### Request 1: Register with Email Only
```graphql
mutation {
  requestOTP(email: "customer@example.com") {
    success
    errors {
      field
      code
      message
    }
  }
}
```

**Response:**
```json
{
  "data": {
    "requestOTP": {
      "success": true,
      "errors": []
    }
  }
}
```

**What happens:**
- New customer created with provided email
- OTP sent via email
- Customer is active and ready to verify

### Request 2: Verify OTP using Email
```graphql
mutation {
  # Note: Still requires phone number for verification
  verifyOTP(phoneNumber: "+1234567890", otpCode: "123456") {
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
```

---

## Scenario 4: Staff User Blocked (Not Allowed)

### Request: Staff User Tries OTP
```graphql
mutation {
  requestOTP(phoneNumber: "+5555555555") {
    success
    errors {
      field
      code
      message
    }
  }
}
```

**Response:**
```json
{
  "data": {
    "requestOTP": {
      "success": false,
      "errors": [
        {
          "field": "phone_number",
          "code": "INVALID_CREDENTIALS",
          "message": "OTP authentication is only available for customers."
        }
      ]
    }
  }
}
```

**What happens:**
- Staff user (is_staff=true) is rejected
- OTP is NOT generated
- Clear error message is shown

---

## Scenario 5: Error Cases

### Invalid Phone Number / Email
```graphql
mutation {
  requestOTP(phoneNumber: "") {
    success
    errors {
      field
      code
      message
    }
  }
}
```

**Response:**
```json
{
  "data": {
    "requestOTP": {
      "success": false,
      "errors": [
        {
          "field": "phone_number",
          "code": "REQUIRED",
          "message": "Provide phoneNumber or email."
        }
      ]
    }
  }
}
```

### Wrong OTP Code
```graphql
mutation {
  verifyOTP(phoneNumber: "+1234567890", otpCode: "000000") {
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
```

**Response:**
```json
{
  "data": {
    "verifyOTP": {
      "token": null,
      "refreshToken": null,
      "csrfToken": null,
      "user": null,
      "errors": [
        {
          "field": "otp_code",
          "code": "INVALID_CREDENTIALS",
          "message": "Invalid OTP code."
        }
      ]
    }
  }
}
```

### Expired OTP (> 10 minutes old)
```graphql
mutation {
  verifyOTP(phoneNumber: "+1234567890", otpCode: "123456") {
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
```

**Response:**
```json
{
  "data": {
    "verifyOTP": {
      "token": null,
      "refreshToken": null,
      "csrfToken": null,
      "user": null,
      "errors": [
        {
          "field": "otp_code",
          "code": "INVALID",
          "message": "OTP code expired."
        }
      ]
    }
  }
}
```

---

## API Notes

### Request OTP Mutation
- **Arguments:**
  - `phoneNumber` (optional): Phone number for SMS delivery
  - `email` (optional): Email for email delivery
  - **Required:** At least one of `phoneNumber` or `email`

- **Returns:**
  - `success` (Boolean): OTP sent successfully
  - `errors` (List): Any validation errors

### Verify OTP Mutation
- **Arguments:**
  - `phoneNumber` (required): Customer's phone number
  - `otpCode` (required): 6-digit OTP code
  - `audience` (optional): Custom JWT audience

- **Returns:**
  - `token` (String): JWT access token for API calls
  - `refreshToken` (String): JWT refresh token (use in refresh endpoint)
  - `csrfToken` (String): CSRF protection token
  - `user` (Object): Authenticated user details
  - `errors` (List): Any validation errors

---

## Developer Notes

### Auto-Created Customer Email Format
When a customer is created via phone number only, the email is generated as:
```
phone_{sanitized_phone_number}@customer.local
```

Examples:
- Phone: `+1234567890` → Email: `phone_1234567890@customer.local`
- Phone: `+1-234-567-890` → Email: `phone_1234567890@customer.local`

If the generated email already exists, a counter is appended:
```
phone_1234567890_1@customer.local
phone_1234567890_2@customer.local
```

### Customer Characteristics
All auto-created and verified OTP customers have:
- `is_staff = False` (regular customer)
- `is_active = True` (account active)
- `is_confirmed = True` (email confirmed by default)
- `otp_verified = True` (after successful verification)

### Security
- Staff users (is_staff=True) **cannot** use OTP authentication
- OTP codes are 6 digits and last 10 minutes
- OTP is cleared immediately after successful verification
- JWT tokens are used for subsequent API calls
- Rate limiting should be applied to prevent spam
