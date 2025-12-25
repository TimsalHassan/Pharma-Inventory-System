from django.shortcuts import render
from medicines.models import Medicine, Category
from orders.models import Order
from django.db.models import Sum, Count, F
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models.functions import TruncDate
from datetime import timedelta, date
from django.db.models import DecimalField, ExpressionWrapper
import json


@login_required
def index(request):
    today = timezone.now().date()
    # Orders and counts
    orders_qs = Order.objects.order_by('-created_at')
    total_orders = orders_qs.count()

    # Medicines
    total_medicines = Medicine.objects.count()
    low_stock = Medicine.objects.filter(stock__lte=10).count()
    expired_qs = Medicine.objects.filter(expiry_date__lt=today)
    expiring_soon_qs = Medicine.objects.filter(expiry_date__gt=today, expiry_date__lte=today + timedelta(days=30))

    # Sales total (price * quantity)
    from orders.models import OrderItem
    total_sales_agg = OrderItem.objects.aggregate(
        total=Sum(ExpressionWrapper(F('price') * F('quantity'), output_field=DecimalField()))
    )
    total_sales = total_sales_agg['total'] or 0

    # Orders over last 30 days
    since = timezone.now() - timedelta(days=30)
    orders_over_time_qs = Order.objects.filter(created_at__gte=since).annotate(date=TruncDate('created_at')).values('date').annotate(count=Count('id')).order_by('date')
    orders_labels = [d['date'].strftime('%Y-%m-%d') if isinstance(d['date'], date) else str(d['date']) for d in orders_over_time_qs]
    orders_values = [d['count'] for d in orders_over_time_qs]

    # Stock per category
    category_qs = Category.objects.annotate(stock=Sum('medicines__stock')).values('name', 'stock')
    category_names = [c['name'] for c in category_qs]
    category_stocks = [c['stock'] or 0 for c in category_qs]

    recent_orders = orders_qs[:10]

    context = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_medicines': total_medicines,
        'low_stock': low_stock,
        'expired_count': expired_qs.count(),
        'expiring_soon_count': expiring_soon_qs.count(),
        'orders_labels_json': json.dumps(orders_labels),
        'orders_values_json': json.dumps(orders_values),
        'category_names_json': json.dumps(category_names),
        'category_stocks_json': json.dumps(category_stocks),
        'recent_orders': recent_orders,
    }

    return render(request, 'dashboard/index.html', context)
