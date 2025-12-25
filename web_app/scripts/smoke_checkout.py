import os
import sys
# ensure project root is on PYTHONPATH so Django settings can be imported
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root not in sys.path:
    sys.path.insert(0, root)
os.environ.setdefault('DJANGO_SETTINGS_MODULE','med_inv.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
from django.test import Client
from medicines.models import Medicine
from orders.models import Cart, CartItem, Order
from datetime import date, timedelta
User = get_user_model()
# create/get user
u, created = User.objects.get_or_create(username='smoke_cart_user', defaults={'email':'smoke@example.com'})
if created:
    u.set_password('testpass')
    u.save()
# ensure medicine
med, _ = Medicine.objects.get_or_create(name='SmokeMed', defaults={'price':9.99,'stock':100, 'description':'test','status':'in', 'expiry_date': date.today() + timedelta(days=365)})
# create DB cart
cart_obj, _ = Cart.objects.get_or_create(user=u)
CartItem.objects.filter(cart=cart_obj).delete()
ci = CartItem.objects.create(cart=cart_obj, medicine=med, quantity=2)
print('Created DB cart for user', u.username, 'with', ci.quantity, 'x', med.name)
# use client to login and post checkout
c = Client()
# ensure password
u.set_password('testpass')
u.save()
logged = c.login(username=u.username, password='testpass')
print('Logged in:', logged)
resp = c.post('/checkout/', {'first_name':'Smoke','last_name':'User','email':'smoke@example.com','address':'123 Test','phone':'12345','zipcode':'00000','state':'TestState','country':'Nowhere'})
print('Checkout POST status_code:', resp.status_code)
if resp.status_code in (301,302):
    print('Redirected to:', resp['Location'])
# list orders for user
orders = Order.objects.filter(user=u)
print('Orders for user:', orders.count())
if orders.exists():
    o = orders.order_by('-id').first()
    print('Latest order id:', o.id, 'items:', list(o.items.values('medicine_id','quantity')))
