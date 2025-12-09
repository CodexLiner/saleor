from saleor.whatsapp.services.user_service import get_user
from saleor.whatsapp.services.sender import send_message, send_language_buttons, send_main_menu_buttons
from saleor.whatsapp.constants.greetings import GREETINGS


def handle_new_user(phone, text, session):
    user = get_user(phone)

    if user:
        greeting = GREETINGS.get(user.language_code, "Hello")
        send_message(phone, f"{greeting} {user.first_name}")
        send_main_menu_buttons(phone)
        return "MAIN_MENU"

    send_language_buttons(phone)
    return "WAITING_LANGUAGE"
