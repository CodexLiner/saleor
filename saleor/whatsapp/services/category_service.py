from saleor.product.models import Category

def get_active_categories(limit=10):
    return Category.objects.filter(parent__isnull=True).only("id", "name", "slug")[:limit]
