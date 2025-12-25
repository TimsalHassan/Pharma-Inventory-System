from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver

@receiver(user_logged_in)
def load_cart_into_session(sender, request, user, **kwargs):
    """When a user logs in, prefer any session cart (guest changes) over the saved JSON cart.
    - If session cart exists: overwrite user's saved JSON cart and mirror into DB Cart/CartItem.
    - If session cart empty and user has saved JSON cart: load it into session.
    This prevents accidental quantity doubling which happened when merging both ways.
    """
    try:
        session_cart = request.session.get('cart', {}) or {}
    except Exception:
        session_cart = {}

    try:
        user_cart = user.cart or {}
    except Exception:
        user_cart = {}

    # If user had a session cart (guest), prefer it and persist to user + DB
    if session_cart:
        try:
            user.cart = session_cart
            user.save(update_fields=['cart'])
        except Exception:
            pass
        # sync to DB Cart/CartItem
        try:
            from orders.models import Cart, CartItem
            cart_obj, _ = Cart.objects.get_or_create(user=user)
            # replace DB cart items with session_cart
            cart_obj.items.all().delete()
            for pk, qty in session_cart.items():
                try:
                    CartItem.objects.create(cart=cart_obj, medicine_id=int(pk), quantity=int(qty))
                except Exception:
                    continue
        except Exception:
            pass
        request.session['cart'] = session_cart
    else:
        # no session cart: load saved user cart into session
        if user_cart:
            request.session['cart'] = user_cart

@receiver(user_logged_out)
def save_session_cart_to_user(sender, request, user, **kwargs):
    """When a user logs out, persist the session cart back to the user model and DB cart."""
    if not user:
        return
    try:
        session_cart = request.session.get('cart', {}) or {}
    except Exception:
        session_cart = {}
    try:
        user.cart = session_cart
        user.save(update_fields=['cart'])
    except Exception:
        pass
    # Also mirror into DB cart
    try:
        from orders.models import Cart, CartItem
        cart_obj, _ = Cart.objects.get_or_create(user=user)
        cart_obj.items.all().delete()
        for pk, qty in session_cart.items():
            try:
                CartItem.objects.create(cart=cart_obj, medicine_id=int(pk), quantity=int(qty))
            except Exception:
                continue
    except Exception:
        pass
