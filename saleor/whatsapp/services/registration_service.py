from saleor.account.models import User


def register_user(phone, name, language="en"):
    return User.objects.create(
        email=f"{phone}@autogen.local",
        phone_number=phone,
        first_name=name,
        language_code=language,
        is_active=True,
    )
