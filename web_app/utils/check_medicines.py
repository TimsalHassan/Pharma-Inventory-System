import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'med_inv.settings')

import django
django.setup()

from django.test import Client

c = Client()


r1 = c.get('/', HTTP_HOST='127.0.0.1:8000')
print('LIST', r1.status_code)
print(r1.content[:300])

r2 = c.get('/medicine/1/', HTTP_HOST='127.0.0.1:8000')
print('DETAIL', r2.status_code)
print(r2.content[:300])

