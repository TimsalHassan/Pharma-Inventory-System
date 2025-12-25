from django.db import models
from django.conf import settings

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending','Pending'),
        ('processing','Processing'),
        ('completed','Completed'),
        ('cancelled','Cancelled'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    # Customer contact & delivery details
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    zipcode = models.CharField(max_length=20, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def total(self):
        return sum(item.subtotal() for item in self.items.all())

    def save(self, *args, **kwargs):
        # detect status transition to 'completed' to deduct stock
        previous_status = None
        if self.pk:
            try:
                previous = Order.objects.get(pk=self.pk)
                previous_status = previous.status
            except Order.DoesNotExist:
                previous_status = None

        super().save(*args, **kwargs)

        # If order just became completed (or was created as completed), deduct inventory
        if self.status == 'completed' and previous_status != 'completed':
            for item in self.items.select_related('medicine').all():
                med = item.medicine
                if not med:
                    continue
                try:
                    med.stock = max(0, med.stock - item.quantity)
                    if med.stock == 0:
                        med.status = 'out'
                    med.save()
                except Exception:
                    continue


class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='db_carts')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        uname = getattr(self.user, 'username', 'anonymous') if self.user else 'anonymous'
        return f"Cart({self.pk}) for {uname}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    medicine = models.ForeignKey('medicines.Medicine', on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart','medicine')

    def subtotal(self):
        return (self.medicine.price if self.medicine else 0) * self.quantity

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    medicine = models.ForeignKey('medicines.Medicine', on_delete=models.SET_NULL, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.price * self.quantity
