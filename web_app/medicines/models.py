from django.db import models
from django.utils import timezone

class Category(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name

class Medicine(models.Model):
    STATUS_CHOICES = (
        ('available','Available'),
        ('out','Out of Stock'),
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='medicines')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    expiry_date = models.DateField()
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='medicines/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')

    def is_expired(self):
        return self.expiry_date < timezone.now().date()

    def expiring_soon(self, days=30):
        return 0 <= (self.expiry_date - timezone.now().date()).days <= days

    def __str__(self):
        return self.name
