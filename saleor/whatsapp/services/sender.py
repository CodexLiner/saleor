import requests
from django.conf import settings


def send_message(phone, text):
    url = (
        f"https://graph.facebook.com/v19.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    )
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "text",
        "text": {"body": text},
    }
    requests.post(url, headers=headers, json=payload, timeout=10)
    
def send_message_otp(phone, text):
    url = (
        f"https://graph.facebook.com/v19.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    )
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "text",
        "text": {"body": text},
    }
    requests.post(url, headers=headers, json=payload, timeout=10)

def send_language_buttons(phone):
    url = (
        f"https://graph.facebook.com/v19.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    )
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {
                "text": "Hi 👋 Welcome to SmartAgri 🌱\nLet’s get started. Please select your language"
            },
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "lang_en", "title": "English"}},
                    {"type": "reply", "reply": {"id": "lang_hi", "title": "हिन्दी"}},
                    {"type": "reply", "reply": {"id": "lang_ar", "title": "Arabic"}},
                ]
            },
        },
    }
    requests.post(url, headers=headers, json=payload, timeout=10)

def send_main_menu_buttons(phone):
    url = f"https://graph.facebook.com/v19.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {
                "text": "What would you like to do next?"
            },
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "menu_products", "title": "🛒 View Products"}},
                    {"type": "reply", "reply": {"id": "menu_categories", "title": "📂 View Categories"}},
                    {"type": "reply", "reply": {"id": "menu_orders", "title": "📦 My Orders"}},
                ]
            }
        }
    }
    requests.post(url, headers=headers, json=payload, timeout=10)

def send_product_list(phone, products):
    url = f"https://graph.facebook.com/v23.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "template",
        "template": {
            "name": "smartagri_products_carousel",
            "language": {
                "code": "en_US"
            },
            "components": [
                {
                    "type": "body",
                    "parameters": []
                },
                {
                    "type": "carousel",
                    "cards": [
                        {
                            "components": [
                                {
                                    "type": "header",
                                    "parameters": [
                                        {
                                            "type": "image",
                                            "image": {
                                                "link": products[0].media.first().image.url
                                            }
                                        }
                                    ]
                                },
                                {
                                    "type": "buttons",
                                    "sub_type": "url",
                                    "index": "1",
                                    "parameters": [
                                        {
                                            "type": "text",
                                            "text": f"https://yourstore.com/product/{products[0].slug}"
                                        }
                                    ]
                                }
                            ]
                        },
                        {
                            "components": [
                                {
                                    "type": "header",
                                    "parameters": [
                                        {
                                            "type": "image",
                                            "image": {
                                                "link": products[1].media.first().image.url
                                            }
                                        }
                                    ]
                                },
                                {
                                    "type": "buttons",
                                    "sub_type": "url",
                                    "index": "1",
                                    "parameters": [
                                        {
                                            "type": "text",
                                            "text": f"https://yourstore.com/product/{products[1].slug}"
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    }

    requests.post(url, headers=headers, json=payload, timeout=10)

def send_category_buttons(phone, categories):
    url = f"https://graph.facebook.com/v19.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    buttons = []

    for category in categories[:3]:
        buttons.append({
            "type": "reply",
            "reply": {
                "id": f"category_{category.id}",
                "title": category.name[:20]
            }
        })

    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {
                "text": "📂 Please select a category"
            },
            "action": {
                "buttons": buttons
            }
        }
    }

    requests.post(url, headers=headers, json=payload, timeout=10)
