from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.index, name='index'),
    path('sales/csv/', views.sales_csv, name='sales_csv'),
    path('sales/pdf/', views.sales_pdf, name='sales_pdf'),
]
