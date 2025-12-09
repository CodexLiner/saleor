from saleor.account.models import User


def get_user(phone):
    return User.objects.filter(phone_number=phone).first()


def create_user(phone, name, language):
    return User.objects.create(
        email=f"phone_{phone}@customer.local",
        phone_number=phone,
        first_name=name,
        language_code=language,
        is_active=True,
    )
