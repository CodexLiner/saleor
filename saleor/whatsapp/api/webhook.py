import json

from django.conf import settings
from django.http import HttpResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from saleor.whatsapp.router import route_message


@method_decorator(csrf_exempt, name="dispatch")
class WhatsAppWebhookView(View):
    def get(self, request, *args, **kwargs):
        mode = request.GET.get("hub.mode")
        token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")

        if mode == "subscribe" and token == settings.WHATSAPP_VERIFY_TOKEN:
            return HttpResponse(challenge)

        return HttpResponse(status=403)

    def post(self, request, *args, **kwargs):
        try:
            body = json.loads(request.body.decode("utf-8"))
            msg = body["entry"][0]["changes"][0]["value"]["messages"][0]

            phone = msg["from"]

            if msg["type"] == "interactive":
                text = msg["interactive"]["button_reply"]["id"]
            else:
                text = msg["text"]["body"]

        except Exception:
            return HttpResponse(status=200)

        route_message(phone, text)

        return HttpResponse(status=200)
