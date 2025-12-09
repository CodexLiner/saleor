from saleor.whatsapp.services.session_service import get_session, set_session, clear_session
from saleor.whatsapp.states.language_select import handle_language_select
from saleor.whatsapp.states.main_menu import handle_main_menu
from saleor.whatsapp.states.name_collect import handle_name_collect
from saleor.whatsapp.states.new_user import handle_new_user

STATE_HANDLERS = {
    "NEW": handle_new_user,
    "WAITING_LANGUAGE": handle_language_select,
    "WAITING_NAME": handle_name_collect,
    "MAIN_MENU": handle_main_menu
}

RESET_KEYWORDS = {
    "hi", "hello", "hey", "hii", "hiii", "helo", "helloo",
    "start", "restart", "reset", "begin", "init",
    "yo", "yaa", "yoo",
    "good morning", "good afternoon", "good evening", "good night",
    "gm", "ga", "ge", "gn",
    "hola", "namaste", "salam", "assalam", "assalamu alaikum",
    "bonjour", "ciao", "ola", "hallo",
    "sup", "wassup", "what's up", "whats up",
    "menu", "main menu", "back to start", "home"
}


def route_message(phone, text):
    normalized = text.strip().lower()

    if normalized in RESET_KEYWORDS:
        clear_session(phone)
        session = {"state": "NEW"}
        set_session(phone, session)

        handler = STATE_HANDLERS["NEW"]
        next_state = handler(phone, text, session)

        if next_state:
            session["state"] = next_state
            set_session(phone, session)

        return

    session = get_session(phone)

    if not session:
        session = {"state": "NEW"}

    handler = STATE_HANDLERS.get(session["state"], handle_new_user)
    next_state = handler(phone, text, session)

    if next_state:
        session["state"] = next_state
        set_session(phone, session)
