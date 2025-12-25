import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','med_inv.settings')
import django
django.setup()
from django.test import Client
from users.models import User

# Clean up test user if exists
User.objects.filter(username='autologintest').delete()

c = Client()

# Register a new user with follow=True to see the redirect chain
resp = c.post('/users/register/', {'username':'autologintest','password1':'testpass123','password2':'testpass123','email':'autologin@t.com','role':'customer'}, HTTP_HOST='127.0.0.1:8000', follow=True)
print('Final status after registration:', resp.status_code)
print('Final URL:', resp.request['PATH_INFO'])
print('User authenticated?', resp.context['user'].is_authenticated if resp.context and 'user' in resp.context else 'N/A')
print('Username:', resp.context['user'].username if resp.context and 'user' in resp.context else 'N/A')
