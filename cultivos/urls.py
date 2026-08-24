"""Rutas de la app cultivos: el router genera el CRUD y las dos acciones personalizadas."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ParcelaViewSet

router = DefaultRouter()
router.register(r'parcelas', ParcelaViewSet, basename='parcela')

urlpatterns = [
    path('', include(router.urls)),
]
