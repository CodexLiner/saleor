from saleor.whatsapp.constants.languages import LANGUAGES
from saleor.whatsapp.services.sender import send_message


def handle_language_select(phone, text, session):
    if text not in LANGUAGES:
        send_message(phone, "Please select a valid language")
        return "WAITING_LANGUAGE"

    session["language"] = LANGUAGES[text][0]
    send_message(phone, "Please enter your name")
    return "WAITING_NAME"
