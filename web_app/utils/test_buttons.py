import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','med_inv.settings')
import django
django.setup()
from django.test import Client

c = Client()

# Test login page has register button
resp = c.get('/users/login/', HTTP_HOST='127.0.0.1:8000')
print('Login page status:', resp.status_code)
print('Has register button?', b'/users/register/' in resp.content)

# Test navbar has register button when not authenticated
resp = c.get('/', HTTP_HOST='127.0.0.1:8000')
print('Home page status:', resp.status_code)
print('Navbar has register button?', b'/users/register/' in resp.content)
