import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','med_inv.settings')
import django
django.setup()
from django.test import Client

c = Client()

# Test home page with categories
resp = c.get('/', HTTP_HOST='127.0.0.1:8000')
print('Home page status:', resp.status_code)
print('Has theme toggle?', b'themeToggle' in resp.content)
print('Has icons?', b'bi-capsule' in resp.content and b'bi-prescription2' in resp.content)
print('Has categories dropdown?', b'categoriesCollapse' in resp.content)
print('Has dark mode script?', b'data-bs-theme' in resp.content)
