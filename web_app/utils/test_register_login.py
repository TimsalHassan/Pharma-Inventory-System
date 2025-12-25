import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','med_inv.settings')
import django
django.setup()
from django.test import Client
from users.models import User

# Clean up test user if exists
User.objects.filter(username='newtestuser').delete()

c = Client()
resp = c.post('/users/register/', {'username':'newtestuser','password1':'testpass123','password2':'testpass123','email':'newt@t.com','role':'customer'}, HTTP_HOST='127.0.0.1:8000')
print('POST register', resp.status_code)
print('Location:', resp.get('Location'))
print('Redirects to medicines list?', '/medicines/' in (resp.get('Location') or '/'))
