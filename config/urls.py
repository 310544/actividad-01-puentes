"""Rutas del proyecto: /admin/, la API en /api/ y el login del navegador de DRF."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('cultivos.urls')),
    path('api-auth/', include('rest_framework.urls')),
]
