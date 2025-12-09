from datetime import timedelta

from django.core.cache import cache

SESSION_TTL = 60 * 60  # 60 minutes


def get_session(phone):
    return cache.get(f"wa_session_{phone}")


def set_session(phone, data):
    cache.set(f"wa_session_{phone}", data, timeout=SESSION_TTL)


def clear_session(phone):
    cache.delete(f"wa_session_{phone}")
