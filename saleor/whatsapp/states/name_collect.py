from saleor.whatsapp.services.sender import send_message, send_main_menu_buttons
from saleor.whatsapp.services.user_service import create_user, get_user
from saleor.whatsapp.constants.greetings import GREETINGS


def handle_name_collect(phone, text, session):
    existing_user = get_user(phone)

    if existing_user:
        greeting = GREETINGS.get(existing_user.language_code, "Hello")
        send_message(phone, f"{greeting} {existing_user.first_name}")
        send_main_menu_buttons(phone)
        return "MAIN_MENU"

    name = text
    language = session["language"]

    create_user(phone, name, language)

    greeting = GREETINGS.get(language, "Hello")
    send_message(phone, f"{greeting} {name}, you are registered ✅")

    send_main_menu_buttons(phone)

    return "MAIN_MENU"
