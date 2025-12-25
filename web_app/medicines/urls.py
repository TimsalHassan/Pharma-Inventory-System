from django.urls import path
from . import views

app_name = 'medicines'

urlpatterns = [
    path('', views.medicine_list, name='list'),
    path('medicine/<int:pk>/', views.medicine_detail, name='detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/update/<int:pk>/', views.cart_update, name='cart_update'),
    path('cart/remove/<int:pk>/', views.cart_remove, name='cart_remove'),
    path('cart/add/<int:pk>/', views.cart_add, name='cart_add'),
    path('checkout/', views.checkout, name='checkout'),
    # staff/admin CRUD
    path('manage/', views.manage_list, name='manage_list'),
    path('manage/add/', views.medicine_create, name='create'),
    path('manage/<int:pk>/edit/', views.medicine_update, name='update'),
    path('manage/<int:pk>/delete/', views.medicine_delete, name='delete'),
    path('category/add/', views.category_create, name='category_create'),
]
