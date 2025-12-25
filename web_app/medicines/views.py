from django.shortcuts import render, get_object_or_404, redirect
from .models import Medicine, Category
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import MedicineForm, CategoryForm
from users.decorators import require_roles
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

def medicine_list(request):
    q = request.GET.get('q','')
    cat = request.GET.get('category','')
    medicines = Medicine.objects.all()
    if q:
        medicines = medicines.filter(name__icontains=q)
    if cat:
        medicines = medicines.filter(category__id=cat)
    categories = Category.objects.all()
    return render(request, 'medicines/list.html', {'medicines':medicines,'categories':categories})

def medicine_detail(request, pk):
    med = get_object_or_404(Medicine, pk=pk)
    return render(request, 'medicines/detail.html', {'medicine':med})

# Simple session-based cart
@login_required
def cart_view(request):
    # ensure session cart is loaded from user.cart for authenticated users
    if request.user.is_authenticated:
        try:
            user_cart = request.user.cart or {}
        except Exception:
            user_cart = {}
        if not request.session.get('cart') and user_cart:
            request.session['cart'] = user_cart
    cart = request.session.get('cart', {})
    items = []
    total = 0
    # If user is authenticated, prefer DB cart if present
    if request.user.is_authenticated:
        try:
            cart_obj = DBCart.objects.filter(user=request.user).order_by('-id').first()
            if cart_obj and cart_obj.items.exists():
                for ci in cart_obj.items.select_related('medicine'):
                    med = ci.medicine
                    if med is None:
                        continue
                    qty = int(ci.quantity)
                    subtotal = med.price * qty
                    items.append({'medicine':med,'qty':qty,'subtotal':subtotal})
                    total += subtotal
                return render(request, 'medicines/cart.html', {'items':items,'total':total})
        except Exception:
            pass
    for pk, qty in cart.items():
        try:
            med = Medicine.objects.get(pk=pk)
        except Medicine.DoesNotExist:
            continue
        # ensure qty is int
        qty = int(qty)
        subtotal = med.price * qty
        items.append({'medicine':med,'qty':qty,'subtotal':subtotal})
        total += subtotal
    return render(request, 'medicines/cart.html', {'items':items,'total':total})


@login_required
def cart_add(request, pk):

    # previous implementation moved under login_required decorator
    cart = request.session.get('cart', {})
    qty = int(request.POST.get('quantity',1)) if request.method=='POST' else 1
    med = get_object_or_404(Medicine, pk=pk)
    current = int(cart.get(str(pk), 0))
    # cap to available stock
    allowed = max(0, med.stock - current)
    if allowed <= 0:
        messages.error(request, 'No more stock available for this medicine.')
        return redirect('medicines:detail', pk=pk)
    add_qty = min(qty, allowed)
    cart[str(pk)] = current + add_qty
    request.session['cart'] = cart
    # persist cart to user storage and DB cart if authenticated
    if request.user.is_authenticated:
        try:
            request.user.cart = request.session.get('cart', {}) or {}
            request.user.save(update_fields=['cart'])
        except Exception:
            pass
        try:
            cart_obj, _ = DBCart.objects.get_or_create(user=request.user)
            ci, created = DBCartItem.objects.get_or_create(cart=cart_obj, medicine=med)
            if not created:
                ci.quantity = int(ci.quantity) + add_qty
            else:
                ci.quantity = add_qty
            ci.save()
        except Exception:
            pass
    if add_qty < qty:
        messages.warning(request, f'Only {add_qty} items were added due to stock limits.')
    else:
        messages.success(request, 'Added to cart')
    return redirect('medicines:cart')


@require_POST
def cart_update(request, pk):
    """Update the quantity for a cart item, validating against stock."""
    cart = request.session.get('cart', {})
    med = get_object_or_404(Medicine, pk=pk)
    try:
        qty = int(request.POST.get('quantity', 0))
    except (ValueError, TypeError):
        messages.error(request, 'Invalid quantity')
        return redirect('medicines:cart')

    if qty <= 0:
        # remove item
        cart.pop(str(pk), None)
        request.session['cart'] = cart
        messages.info(request, 'Item removed from cart')
        return redirect('medicines:cart')

    # cap to stock
    if qty > med.stock:
        qty = med.stock
        messages.warning(request, f'Quantity limited to available stock ({med.stock}).')

    cart[str(pk)] = qty
    request.session['cart'] = cart
    if request.user.is_authenticated:
        try:
            request.user.cart = request.session.get('cart', {}) or {}
            request.user.save(update_fields=['cart'])
        except Exception:
            pass
        try:
            cart_obj, _ = DBCart.objects.get_or_create(user=request.user)
            if qty <= 0:
                DBCartItem.objects.filter(cart=cart_obj, medicine_id=pk).delete()
            else:
                ci, created = DBCartItem.objects.get_or_create(cart=cart_obj, medicine_id=pk)
                ci.quantity = qty
                ci.save()
        except Exception:
            pass
    messages.success(request, 'Cart updated')
    return redirect('medicines:cart')


@require_POST
def cart_remove(request, pk):
    cart = request.session.get('cart', {})
    if str(pk) in cart:
        cart.pop(str(pk))
        request.session['cart'] = cart
        if request.user.is_authenticated:
            try:
                request.user.cart = request.session.get('cart', {}) or {}
                request.user.save(update_fields=['cart'])
            except Exception:
                pass
            try:
                cart_obj = DBCart.objects.filter(user=request.user).order_by('-id').first()
                if cart_obj:
                    DBCartItem.objects.filter(cart=cart_obj, medicine_id=pk).delete()
            except Exception:
                pass
        messages.info(request, 'Item removed from cart')
    return redirect('medicines:cart')

from orders.models import Order, OrderItem, Cart as DBCart, CartItem as DBCartItem

@login_required
def checkout(request):
    selected_address = None
    # allow prefill from address id
    addr_id = request.GET.get('address_id') or request.POST.get('address_id')
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        # if user is authenticated and session cart empty, use DB cart
        if request.user.is_authenticated and not cart:
            try:
                cart_obj = DBCart.objects.filter(user=request.user).order_by('-id').first()
                if cart_obj:
                    cart = {str(ci.medicine_id): int(ci.quantity) for ci in cart_obj.items.all() if ci.medicine_id}
            except Exception:
                cart = request.session.get('cart', {})
        if not cart:
            messages.error(request, 'Cart is empty')
            return redirect('medicines:list')
        if addr_id:
            try:
                from users.models import Address
                selected_address = Address.objects.filter(user=request.user, pk=int(addr_id)).first()
            except Exception:
                selected_address = None
        # collect checkout fields
        address = request.POST.get('address', '')
        phone = request.POST.get('phone', '')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        zipcode = request.POST.get('zipcode', '')
        state = request.POST.get('state', '')
        country = request.POST.get('country', '')
        email = request.POST.get('email', '')
        order = Order.objects.create(
            user=request.user,
            address=address,
            phone=phone,
            first_name=first_name,
            last_name=last_name,
            zipcode=zipcode,
            state=state,
            country=country,
            email=email,
            status='pending'
        )
        for pk, qty in cart.items():
            med = Medicine.objects.get(pk=pk)
            OrderItem.objects.create(order=order, medicine=med, price=med.price, quantity=qty)
            # stock will be adjusted when the order status becomes 'completed'
        request.session['cart'] = {}
        # persist empty cart to user
        if request.user.is_authenticated:
            try:
                request.user.cart = {}
                request.user.save(update_fields=['cart'])
            except Exception:
                pass
            try:
                cart_obj = DBCart.objects.filter(user=request.user).order_by('-id').first()
                if cart_obj:
                    cart_obj.items.all().delete()
            except Exception:
                pass
        messages.success(request, 'Order placed')
        return redirect('orders:detail', pk=order.pk)
    return render(request, 'medicines/checkout.html', {'selected_address': selected_address})


@require_roles('admin','staff')
@login_required
def manage_list(request):
    meds = Medicine.objects.order_by('-id')
    return render(request, 'medicines/manage_list.html', {'medicines': meds})


@require_roles('admin','staff')
@login_required
def medicine_create(request):
    if request.method == 'POST':
        form = MedicineForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Medicine created')
            return redirect('medicines:manage_list')
    else:
        form = MedicineForm()
    return render(request, 'medicines/form.html', {'form': form, 'title': 'Add Medicine'})


@require_roles('admin','staff')
@login_required
def medicine_update(request, pk):
    med = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        form = MedicineForm(request.POST, request.FILES, instance=med)
        if form.is_valid():
            form.save()
            messages.success(request, 'Medicine updated')
            return redirect('medicines:manage_list')
    else:
        form = MedicineForm(instance=med)
    return render(request, 'medicines/form.html', {'form': form, 'title': 'Edit Medicine'})


@require_roles('admin','staff')
@login_required
def medicine_delete(request, pk):
    med = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        med.delete()
        messages.success(request, 'Medicine deleted')
        return redirect('medicines:manage_list')
    return render(request, 'medicines/confirm_delete.html', {'medicine': med})


@require_roles('admin','staff')
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created')
            return redirect('medicines:list')
    else:
        form = CategoryForm()
    return render(request, 'medicines/category_form.html', {'form': form})
