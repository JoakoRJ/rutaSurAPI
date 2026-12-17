from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Toda la API de RutaSur queda bajo /api/
    path('api/', include('taller.urls')),
]
