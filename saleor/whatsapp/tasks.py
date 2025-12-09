from celery import shared_task
from saleor.whatsapp.services.session_service import get_session, clear_session
from saleor.whatsapp.services.sender import send_message


@shared_task(bind=True)
def expire_whatsapp_session(self, phone):
    session = get_session(phone)

    if session:
        clear_session(phone)
        send_message(phone, "✅ Thank you! Your session has expired.")
