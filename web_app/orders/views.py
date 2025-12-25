from django.shortcuts import render, get_object_or_404
from .models import Order
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def order_list(request):
    if request.user.is_superuser or request.user.role == 'admin':
        orders = Order.objects.all()
    else:
        orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/list.html', {'orders':orders})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if order.user != request.user and not (request.user.is_superuser or request.user.role == 'admin' or request.user.role == 'staff'):
        return render(request, 'users/forbidden.html')
    if request.method == 'POST' and (request.user.is_superuser or request.user.role in ['admin','staff']):
        new_status = request.POST.get('status')
        if new_status in dict(order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            # Inform the acting user via messages (displayed as a toast in base.html)
            try:
                status_display = order.get_status_display()
            except Exception:
                status_display = new_status
            messages.success(request, f"Order #{order.id} status updated to {status_display}.")
    return render(request, 'orders/detail.html', {'order':order})
