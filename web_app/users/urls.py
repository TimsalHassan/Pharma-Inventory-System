from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.users_list, name='index'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('addresses/', views.addresses, name='addresses'),
    path('addresses/add/', views.address_add, name='address_add'),
    path('addresses/<int:pk>/delete/', views.address_delete, name='address_delete'),
    path('quick-update-address/', views.quick_update_address, name='quick_update_address'),
    path('password/change/', views.UserPasswordChangeView.as_view(), name='password_change'),
    path('password/done/', auth_views.PasswordChangeDoneView.as_view(template_name='users/password_change_done.html'), name='password_change_done'),
    path('forbidden/', views.forbidden, name='forbidden'),
    path('list/', views.users_list, name='list'),
    path('role/<int:user_id>/edit/', views.edit_user_role, name='role_edit'),
]
