# Saleor Render Deployment Guide

## Overview
This guide provides step-by-step instructions for deploying the Saleor e-commerce platform with OTP authentication to Render.

## Prerequisites
- GitHub account with repository access
- Render account (render.com)
- Database credentials from Render PostgreSQL

## Deployment Steps

### 1. Database Configuration
Your Render PostgreSQL database details:
- **Hostname**: dpg-d4m0miili9vc73ehsamg-a
- **Port**: 5432
- **Database**: saleor_ms3n
- **User**: saleor
- **External URL**: `postgresql://saleor:VZ8DSG8Ks3jGRLH4sCIQSUOh0hoi2heY@dpg-d4m0miili9vc73ehsamg-a.oregon-postgres.render.com/saleor_ms3n`

### 2. Create Web Service in Render

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **"New +"** → **"Web Service"**
3. Select your GitHub repository (CodexLiner/saleor)
4. Configure service:
   - **Name**: `saleor-api`
   - **Environment**: `Docker`
   - **Branch**: `otp_feature`
   - **Region**: Oregon (or closest to you)

### 3. Environment Variables

Add the following environment variables to your Render service:

\`\`\`
DATABASE_URL=postgresql://saleor:VZ8DSG8Ks3jGRLH4sCIQSUOh0hoi2heY@dpg-d4m0miili9vc73ehsamg-a.oregon-postgres.render.com/saleor_ms3n

CACHE_URL=redis://[your-redis-url]:6379/0
CELERY_BROKER_URL=redis://[your-redis-url]:6379/1

SECRET_KEY=[generate-with-python]
DEBUG=False

ALLOWED_HOSTS=saleor-api.onrender.com,[your-domain]
ALLOWED_CLIENT_HOSTS=[your-frontend-domain]

DEFAULT_FROM_EMAIL=noreply@example.com
EMAIL_URL=[your-smtp-config]

STATIC_URL=/static/
MEDIA_URL=/media/
\`\`\`

### 4. Generate Secret Key

Generate a secure secret key locally:
\`\`\`bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
\`\`\`

### 5. Deploy

1. Click **"Create Web Service"**
2. Render will automatically build and deploy based on the Dockerfile
3. Monitor the deployment in the "Events" tab

### 6. Run Migrations

Once deployment completes:

1. Go to the "Shell" tab in your Render service
2. Run migrations:
   \`\`\`bash
   python manage.py migrate
   \`\`\`
3. Create a superuser (optional):
   \`\`\`bash
   python manage.py createsuperuser
   \`\`\`
4. Collect static files:
   \`\`\`bash
   python manage.py collectstatic --noinput
   \`\`\`

### 7. Test OTP Authentication

Test the OTP endpoints:

\`\`\`graphql
# Request OTP
mutation {
  requestOTP(phoneNumber: "+1234567890") {
    success
    errors { field code message }
  }
}

# Verify OTP
mutation {
  verifyOTP(phoneNumber: "+1234567890", otpCode: "123456") {
    token
    refreshToken
    csrfToken
    user { id email firstName lastName }
    errors { field code message }
  }
}
\`\`\`

## Configuration Files

### .env.render
Contains example environment variables for Render deployment (see .env.render)

### Dockerfile
The project includes a production-ready Dockerfile that:
- Uses Python 3.12
- Installs dependencies with uv package manager
- Collects static files
- Runs uvicorn ASGI server
- Supports multiple workers and graceful shutdown

## SMS Configuration for OTP

Edit saleor/account/otp_utils.py to configure SMS provider:

Supported providers:
- Twilio (recommended)
- AWS SNS
- Nexmo/Vonage
- Firebase Cloud Messaging

## Production Checklist

- [ ] Set DEBUG=False
- [ ] Generate secure SECRET_KEY
- [ ] Configure ALLOWED_HOSTS
- [ ] Set up email configuration
- [ ] Configure file storage (S3)
- [ ] Set up Redis cache
- [ ] Configure SMS provider
- [ ] Test OTP authentication
- [ ] Configure domain/SSL

For more details, see AGENTS.md for OTP implementation details.
