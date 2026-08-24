"""Modelos del dominio: parcelas de cultivo de una asociación de pequeños productores."""

from datetime import timedelta
from decimal import Decimal

from django.db import models
from django.utils import timezone


class Parcela(models.Model):
    """Porción de tierra sembrada con un único cultivo y con un responsable a cargo."""

    class Cultivo(models.TextChoices):
        MAIZ = 'maiz', 'Maíz'
        CAFE = 'cafe', 'Café'
        PAPA = 'papa', 'Papa'
        ARROZ = 'arroz', 'Arroz'
        AGUACATE = 'aguacate', 'Aguacate'
        PLATANO = 'platano', 'Plátano'

    codigo = models.CharField(
        'código catastral',
        max_length=12,
        unique=True,
        blank=False,
        help_text='Formato PAR-### (ej: PAR-014).',
    )
    nombre = models.CharField('nombre del lote', max_length=120, blank=False)
    responsable = models.CharField('agricultor responsable', max_length=120, blank=False)
    cultivo = models.CharField(
        'cultivo sembrado',
        max_length=20,
        choices=Cultivo.choices,
        default=Cultivo.MAIZ,
    )
    area_hectareas = models.DecimalField('área en hectáreas', max_digits=6, decimal_places=2)
    plantas_por_hectarea = models.PositiveIntegerField('densidad (plantas/ha)', default=1000)
    ciclo_dias = models.PositiveIntegerField(
        'ciclo del cultivo en días',
        default=120,
        help_text='Días que transcurren entre la siembra y el punto de cosecha.',
    )
    riego_automatico = models.BooleanField('tiene riego tecnificado', default=False)
    activa = models.BooleanField('en producción', default=True)
    fecha_siembra = models.DateTimeField('fecha y hora de siembra')
    created_at = models.DateTimeField('registrada el', auto_now_add=True)
    updated_at = models.DateTimeField('actualizada el', auto_now=True)

    class Meta:
        ordering = ['fecha_siembra', 'codigo']
        verbose_name = 'parcela'
        verbose_name_plural = 'parcelas'

    def __str__(self):
        return f'{self.codigo} · {self.nombre} ({self.get_cultivo_display()}, {self.area_hectareas} ha)'

    # ------------------------------------------------------------------
    # Lógica de dominio reutilizada por el serializer y por el ViewSet
    # ------------------------------------------------------------------
    @property
    def fecha_cosecha(self):
        """Fecha estimada en la que la parcela llega a su punto de cosecha."""
        return self.fecha_siembra + timedelta(days=self.ciclo_dias)

    @property
    def dias_para_cosecha(self):
        """Días que faltan para cosechar. Negativo = cosecha atrasada."""
        return (self.fecha_cosecha - timezone.now()).days

    @property
    def total_plantas(self):
        """Plantas sembradas en toda la parcela (área × densidad)."""
        return int(Decimal(self.area_hectareas) * self.plantas_por_hectarea)
