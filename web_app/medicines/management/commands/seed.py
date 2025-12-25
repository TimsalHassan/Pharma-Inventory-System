from django.core.management.base import BaseCommand
from users.models import User
from medicines.models import Category, Medicine
from orders.models import Order, OrderItem
from django.utils import timezone
import random

class Command(BaseCommand):
    help = 'Seed database with sample data'

    def handle(self, *args, **options):
        # Create users
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin','admin@example.com','adminpass', role='admin')
        if not User.objects.filter(username='staff').exists():
            User.objects.create_user('staff','staff@example.com','staffpass', role='staff')
        if not User.objects.filter(username='customer').exists():
            User.objects.create_user('customer','cust@example.com','custpass', role='customer')
        # Categories
        cats = ['Painkillers','Antibiotics','Supplements']
        for c in cats:
            Category.objects.get_or_create(name=c)
        # Medicines
        for i in range(1,11):
            cat = Category.objects.order_by('?').first()
            med, created = Medicine.objects.get_or_create(
                name=f'Med-{i}',
                defaults={
                    'description':'Sample med',
                    'category':cat,
                    'price':random.randint(50,500),
                    'expiry_date': timezone.now().date(),
                    'stock': random.randint(0,20),
                }
            )
            # attach sample image if available
            img_path = f'medicines/med-{i}.svg'
            try:
                # only set if no image present
                if not med.image:
                    med.image = img_path
                    med.save()
            except Exception:
                pass
        self.stdout.write(self.style.SUCCESS('Seeded data'))
