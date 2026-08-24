"""Registro de la parcela en el admin de Django (útil para revisar datos sin Postman)."""

from django.contrib import admin

from .models import Parcela


@admin.register(Parcela)
class ParcelaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'responsable', 'cultivo', 'area_hectareas', 'activa')
    list_filter = ('cultivo', 'activa', 'riego_automatico')
    search_fields = ('codigo', 'nombre', 'responsable')
    date_hierarchy = 'fecha_siembra'
