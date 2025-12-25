from medicines.models import Category
from django.db import models

def cart_count(request):
    """Return total quantity in the session cart."""
    cart = request.session.get('cart', {})
    try:
        total = sum(int(q) for q in cart.values())
    except Exception:
        total = 0
    return {'cart_count': total}

def categories_context(request):
    """Return all categories with medicine counts."""
    categories = Category.objects.all()
    return {'categories': categories}
