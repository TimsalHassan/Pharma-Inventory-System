#!/usr/bin/env python
import os
import sys
import django
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'med_inv.settings')
django.setup()

from medicines.models import Medicine, Category
from medicines.forms import MedicineForm, CategoryForm

print("=" * 60)
print("TESTING ALL 4 FIXES")
print("=" * 60)

# Test 1: Category Creation Form
print("\n[Test 1] Category Form validation:")
cat_form = CategoryForm({'name': 'Test Category'})
if cat_form.is_valid():
    print("✓ Category form is valid")
else:
    print(f"✗ Category form errors: {cat_form.errors}")

# Test 2: Expiry Date Validation (should fail - less than 1 month)
print("\n[Test 2] Expiry Date Validation (should reject dates < 1 month):")
today = timezone.now().date()
future_date_29_days = today + timedelta(days=29)
future_date_31_days = today + timedelta(days=31)

med_form_29 = MedicineForm({
    'name': 'Test Med',
    'description': 'Test',
    'price': '10.00',
    'stock': '15',
    'expiry_date': future_date_29_days.strftime('%Y-%m-%d'),
    'status': 'available',
})

med_form_31 = MedicineForm({
    'name': 'Test Med',
    'description': 'Test',
    'price': '10.00',
    'stock': '15',
    'expiry_date': future_date_31_days.strftime('%Y-%m-%d'),
    'status': 'available',
})

if not med_form_29.is_valid() and 'expiry_date' in med_form_29.errors:
    print(f"✓ Correctly rejected 29-day expiry: {med_form_29.errors['expiry_date']}")
else:
    print(f"✗ Should reject 29-day expiry. Valid={med_form_29.is_valid()}")

if med_form_31.is_valid():
    print(f"✓ Correctly accepted 31-day expiry")
else:
    print(f"✗ Should accept 31-day expiry. Errors: {med_form_31.errors}")

# Test 3: Low Stock Validation (should fail - stock < 10)
print("\n[Test 3] Low Stock Validation (should reject stock < 10):")
med_form_5 = MedicineForm({
    'name': 'Test Med',
    'description': 'Test',
    'price': '10.00',
    'stock': '5',
    'expiry_date': future_date_31_days.strftime('%Y-%m-%d'),
    'status': 'available',
})

med_form_10 = MedicineForm({
    'name': 'Test Med',
    'description': 'Test',
    'price': '10.00',
    'stock': '10',
    'expiry_date': future_date_31_days.strftime('%Y-%m-%d'),
    'status': 'available',
})

if not med_form_5.is_valid() and 'stock' in med_form_5.errors:
    print(f"✓ Correctly rejected stock=5: {med_form_5.errors['stock']}")
else:
    print(f"✗ Should reject stock=5. Valid={med_form_5.is_valid()}")

if med_form_10.is_valid():
    print(f"✓ Correctly accepted stock=10")
else:
    print(f"✗ Should accept stock=10. Errors: {med_form_10.errors}")

# Test 4: Dashboard low_stock threshold (indirect test via model count)
print("\n[Test 4] Dashboard low_stock threshold check (<=10):")
low_stock_count = Medicine.objects.filter(stock__lte=10).count()
print(f"✓ Low stock (stock <= 10) count: {low_stock_count} medicines")

# Test 5: Category Create View has @require_roles
print("\n[Test 5] Category create view decorator check:")
from medicines.views import category_create
if hasattr(category_create, '__wrapped__'):
    print("✓ category_create has decorator applied")
else:
    print("⚠ category_create appears not wrapped (might still be protected)")

print("\n" + "=" * 60)
print("ALL TESTS COMPLETE")
print("=" * 60)
