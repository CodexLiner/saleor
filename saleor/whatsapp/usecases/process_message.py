from saleor.whatsapp.constants.greetings import GREETINGS
from saleor.whatsapp.constants.languages import LANGUAGES
from saleor.whatsapp.services.registration_service import register_user
from saleor.whatsapp.services.sender import send_message
from saleor.whatsapp.services.session_service import (
    clear_session,
    get_session,
    set_session,
)
from saleor.whatsapp.services.user_service import get_user


def process_message(phone, text):
    text = text.strip()
    session = get_session(phone)
    user = get_user(phone)

    if not session:
        session = {"state": "NEW"}

    if session["state"] == "NEW":
        if user:
            greeting = GREETINGS.get(user.language_code, "Hello")
            send_message(phone, f"{greeting} {user.first_name}")
            clear_session(phone)
            return

        language_menu = "Select your language:\n1️⃣ English\n2️⃣ Hindi\n3️⃣ Arabic"
        send_message(phone, language_menu)

        set_session(phone, {"state": "WAITING_LANGUAGE"})
        return

    if session["state"] == "WAITING_LANGUAGE":
        if text not in LANGUAGES:
            send_message(phone, "Please select a valid option (1, 2, 3)")
            return

        lang_code = LANGUAGES[text][0]
        set_session(phone, {"state": "WAITING_NAME", "language": lang_code})
        send_message(phone, "Please enter your name")
        return

    if session["state"] == "WAITING_NAME":
        name = text
        language = session["language"]

        register_user(phone, name, language)
        greeting = GREETINGS.get(language, "Hello")
        send_message(phone, f"{greeting} {name}, you are registered ✅")

        clear_session(phone)
        return
