from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include(('users.urls','users'), namespace='users')),
    path('', include(('medicines.urls','medicines'), namespace='medicines')),
    path('orders/', include(('orders.urls','orders'), namespace='orders')),
    path('dashboard/', include(('dashboard.urls','dashboard'), namespace='dashboard')),
    path('reports/', include(('reports.urls','reports'), namespace='reports')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
