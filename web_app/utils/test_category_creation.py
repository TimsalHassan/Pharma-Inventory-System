#!/usr/bin/env python
"""
Test category creation using Django test client
"""
import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'med_inv.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from medicines.models import Category

User = get_user_model()

# Create client
client = Client()

# Authenticate first
print("0. Logging in...")
login_result = client.login(username='admin', password='admin123')
print(f"   Login result: {login_result}")

if not login_result:
    print("   ✗ Login failed!")
    exit(1)

# Get CSRF token from form page
print("\n1. Accessing category form page...")
form_response = client.get('/category/add/', follow=True)
print(f"   Status: {form_response.status_code}")
print(f"   Redirects: {form_response.redirect_chain}")

if form_response.status_code == 200:
    print("   ✓ Form page accessible")
    
    # Extract CSRF token
    import re
    csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', form_response.content.decode())
    csrf_token = csrf_match.group(1) if csrf_match else ''
    print(f"   CSRF token found: {bool(csrf_token)}")
    
    # Try creating a category
    print("\n2. Submitting category creation form...")
    post_data = {
        'name': 'Pain Relief Medicine',
    }
    
    post_response = client.post('/category/add/', post_data, follow=True)
    print(f"   Status: {post_response.status_code}")
    print(f"   Redirects: {post_response.redirect_chain}")
    
    # Check if created
    cat = Category.objects.filter(name='Pain Relief Medicine').first()
    if cat:
        print(f"\n✓ SUCCESS: Category created!")
        print(f"   ID: {cat.id}")
        print(f"   Name: {cat.name}")
    else:
        print(f"\n✗ FAILED: Category not found in database")
        if 'form' in post_response.context:
            print(f"   Form errors: {post_response.context[0].get('form').errors if post_response.context else 'N/A'}")
else:
    print(f"   ✗ Could not access form (status {form_response.status_code})")
