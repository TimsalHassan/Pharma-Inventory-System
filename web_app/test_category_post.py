#!/usr/bin/env python
"""
Test script to verify category creation via HTTP POST
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'med_inv.settings')
sys.path.insert(0, 'c:/Users/MASTER/Desktop/web app')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

User = get_user_model()

# Create a test client
client = Client()

# Get or create an admin user
admin_user = User.objects.filter(username='admin').first()
if not admin_user:
    print("Error: Admin user not found. Please ensure admin user exists.")
    sys.exit(1)

print(f"Admin user: {admin_user.username}, role: {admin_user.role}")

# Login as admin
login_result = client.login(username='admin', password='admin123')
print(f"Login result: {login_result}")

# Try to access category form page
print("\n1. Testing GET /category/add/")
response = client.get('/category/add/')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    print("   ✓ Form page accessible")
    if 'form' in response.context:
        print("   ✓ Form in context")
    if 'csrf_token' in response.content.decode():
        print("   ✓ CSRF token present")
else:
    print(f"   ✗ Failed: {response.status_code}")

# Try to POST a new category
print("\n2. Testing POST /category/add/")
response = client.post('/category/add/', {'name': 'Test Category Post'}, follow=True)
print(f"   Status: {response.status_code}")
print(f"   Redirects: {response.redirect_chain}")

# Check if category was created
from medicines.models import Category
cat = Category.objects.filter(name='Test Category Post').first()
if cat:
    print(f"   ✓ Category created! ID={cat.id}, Name={cat.name}")
else:
    print(f"   ✗ Category not created")
