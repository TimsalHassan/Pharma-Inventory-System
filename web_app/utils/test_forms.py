import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','med_inv.settings')
import django
django.setup()
from django.test import Client

c = Client()

# Test register form
resp = c.get('/users/register/', HTTP_HOST='127.0.0.1:8000')
print('Register form status:', resp.status_code)
print('Has form container?', b'form-container' in resp.content)
print('Has password input?', b'password' in resp.content)

# Test medicine form (requires login as staff)
resp = c.post('/users/login/', {'username':'admin','password':'adminpass'}, HTTP_HOST='127.0.0.1:8000')
resp = c.get('/manage/add/', HTTP_HOST='127.0.0.1:8000')
print('\nMedicine form status:', resp.status_code)
print('Has expiry-highlight?', b'expiry-highlight' in resp.content)
print('Has IMPORTANT badge?', b'IMPORTANT' in resp.content)

# Test category form
resp = c.get('/category/add/', HTTP_HOST='127.0.0.1:8000')
print('\nCategory form status:', resp.status_code)
print('Has form-card?', b'form-card' in resp.content)
