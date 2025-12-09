import logging

from django.utils import timezone

from saleor.channel.models import Channel
from saleor.product.models import ProductChannelListing

logger = logging.getLogger(__name__)


def get_active_products():
    channel = Channel.objects.filter(is_active=True).first()

    if not channel:
        logger.info("No active channel found")
        return []

    now = timezone.now()

    listings = ProductChannelListing.objects.filter(
        channel=channel,
        is_published=True,
        visible_in_listings=True,
        available_for_purchase_at__lte=now,
    ).select_related("product")

    if listings.exists():
        logger.info("Active products found: %d", listings.count())
    else:
        logger.info("No active products found")

    return [l.product for l in listings]
