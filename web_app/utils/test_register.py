import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','med_inv.settings')
import django
django.setup()
from django.test import Client
from users.models import User

c = Client()
resp = c.get('/users/register/', HTTP_HOST='127.0.0.1:8000')
print('GET register', resp.status_code)

resp = c.post('/users/register/', {'username':'testuser','password1':'testpass123','password2':'testpass123','email':'t@t.com','role':'customer'}, HTTP_HOST='127.0.0.1:8000')
print('POST register', resp.status_code)
print('Location header', resp.get('Location'))
print('User exists?', User.objects.filter(username='testuser').exists())
