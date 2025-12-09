from saleor.whatsapp.services.category_service import get_active_categories
from saleor.whatsapp.services.product_service import get_active_products
from saleor.whatsapp.services.sender import (
    send_category_buttons,
    send_main_menu_buttons,
    send_message,
    send_product_list,
)


def handle_main_menu(phone, text, session):
    if text == "menu_products":
        products = get_active_products()

        if not products:
            send_message(phone, "❌ No products available right now.")
            send_main_menu_buttons(phone)
            return "MAIN_MENU"

        send_product_list(phone, products)
        send_message(phone, "Products displayed ✅")
        return "MAIN_MENU"

    if text == "menu_categories":
        categories = get_active_categories()

        if not categories:
            send_message(phone, "❌ No categories available right now.")
            send_main_menu_buttons(phone)
            return "MAIN_MENU"

        send_category_buttons(phone, categories)
        return "MAIN_MENU"
    
    if text == "menu_orders":
        send_message(phone, "📦 You have no orders at the moment.")
        send_message(phone, "Please check back later.")

    send_main_menu_buttons(phone)
    return "MAIN_MENU"
