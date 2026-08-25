"""Serializers del dominio agrícola: traducen Parcela <-> JSON y aplican las reglas de negocio."""

import re
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from rest_framework import serializers

from .models import Parcela

# Reglas numéricas del dominio (documentadas en DOMINIO.md)
AREA_MINIMA = Decimal('0.25')       # menos de 1/4 de hectárea es huerta casera, no parcela
AREA_MAXIMA = Decimal('500')        # tope para un pequeño productor de la asociación
DENSIDAD_MINIMA = 400               # por debajo se desaprovecha el suelo
DENSIDAD_MAXIMA = 12000             # por encima las plantas compiten por luz y nutrientes
DENSIDAD_MAXIMA_CAFE = 6000         # densidad máxima recomendada para café
NOMBRE_MINIMO_CARACTERES = 3        # 'La' o 'A' no identifican un lote en el libro de la finca
CICLO_MINIMO_DIAS = 30
CICLO_MAXIMO_DIAS = 2000
DIAS_MAXIMOS_PROGRAMACION = 30      # no se planea una siembra a más de un mes
ANIOS_MAXIMOS_ANTIGUEDAD = 2        # un lote de hace más de 2 años ya debió cerrarse

PATRON_CODIGO = re.compile(r'^PAR-\d{3}$')


class ParcelaSerializer(serializers.ModelSerializer):
    """Serializer principal de la parcela: tres campos derivados y seis reglas de negocio."""

    estado_cultivo = serializers.SerializerMethodField(read_only=True)
    dias_para_cosecha = serializers.SerializerMethodField(read_only=True)
    total_plantas = serializers.SerializerMethodField(read_only=True)
    cultivo_nombre = serializers.CharField(source='get_cultivo_display', read_only=True)

    class Meta:
        model = Parcela
        fields = [
            'id',
            'codigo',
            'nombre',
            'responsable',
            'cultivo',
            'cultivo_nombre',
            'area_hectareas',
            'plantas_por_hectarea',
            'ciclo_dias',
            'riego_automatico',
            'activa',
            'fecha_siembra',
            'estado_cultivo',
            'dias_para_cosecha',
            'total_plantas',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    # ------------------------------------------------------------------
    # Campos calculados (no existen en la base de datos)
    # ------------------------------------------------------------------
    def get_estado_cultivo(self, obj) -> str:
        """Semáforo operativo de la parcela, derivado de la siembra y del ciclo del cultivo."""
        if not obj.activa:
            return 'en descanso'
        if obj.fecha_siembra > timezone.now():
            return 'siembra programada'

        dias = obj.dias_para_cosecha
        if dias > 30:
            return 'en crecimiento'
        if dias >= 0:
            return 'próxima a cosecha'
        if dias >= -15:
            return 'lista para cosecha'
        return 'cosecha atrasada'

    def get_dias_para_cosecha(self, obj) -> int:
        """Días que faltan para el punto de cosecha (negativo = ya se pasó)."""
        return obj.dias_para_cosecha

    def get_total_plantas(self, obj) -> int:
        """Plantas sembradas en toda la parcela: área x densidad."""
        return obj.total_plantas

    # ------------------------------------------------------------------
    # Reglas de negocio por campo
    # ------------------------------------------------------------------
    def validate_codigo(self, value):
        """Regla 0: el código catastral se registra siempre como PAR-### (tres dígitos)."""
        value = value.strip().upper()
        if not PATRON_CODIGO.match(value):
            raise serializers.ValidationError(
                'El código catastral debe tener el formato PAR-### (por ejemplo PAR-014).'
            )
        return value

    def validate_nombre(self, value):
        """Regla 0b: el nombre del lote debe identificarlo (mínimo 3 caracteres)."""
        value = value.strip()
        if len(value) < NOMBRE_MINIMO_CARACTERES:
            raise serializers.ValidationError(
                f'El nombre del lote debe tener al menos {NOMBRE_MINIMO_CARACTERES} caracteres; '
                f'"{value}" no identifica la parcela dentro de la finca.'
            )
        return value

    def validate_area_hectareas(self, value):
        """Regla 1: área explotable entre 0.25 ha y 500 ha."""
        if value < AREA_MINIMA:
            raise serializers.ValidationError(
                f'Un lote de {value} ha es una huerta casera. La parcela mínima registrable '
                f'es de {AREA_MINIMA} hectáreas.'
            )
        if value > AREA_MAXIMA:
            raise serializers.ValidationError(
                f'{value} ha supera el tope de {AREA_MAXIMA} ha para pequeños productores '
                f'de la asociación.'
            )
        return value

    def validate_plantas_por_hectarea(self, value):
        """Regla 2: densidad agronómica viable, entre 400 y 12000 plantas por hectárea."""
        if value < DENSIDAD_MINIMA:
            raise serializers.ValidationError(
                f'Con {value} plantas/ha se desaprovecha el suelo; el mínimo agronómico '
                f'es {DENSIDAD_MINIMA} plantas por hectárea.'
            )
        if value > DENSIDAD_MAXIMA:
            raise serializers.ValidationError(
                f'{value} plantas/ha es sobresiembra: las plantas competirían por luz y '
                f'nutrientes. El máximo es {DENSIDAD_MAXIMA} plantas por hectárea.'
            )
        return value

    def validate_fecha_siembra(self, value):
        """Regla 3: la siembra no puede programarse a más de 30 días ni tener más de 2 años."""
        ahora = timezone.now()
        if value > ahora + timedelta(days=DIAS_MAXIMOS_PROGRAMACION):
            raise serializers.ValidationError(
                f'No se programan siembras a más de {DIAS_MAXIMOS_PROGRAMACION} días: '
                f'el clima no se planea con tanta anticipación.'
            )
        if value < ahora - timedelta(days=365 * ANIOS_MAXIMOS_ANTIGUEDAD):
            raise serializers.ValidationError(
                f'Una siembra de hace más de {ANIOS_MAXIMOS_ANTIGUEDAD} años corresponde a un '
                f'ciclo ya cerrado; registre la parcela con su siembra vigente.'
            )
        return value

    def validate_ciclo_dias(self, value):
        """El ciclo vegetativo debe ser plausible (entre 30 y 2000 días)."""
        if not CICLO_MINIMO_DIAS <= value <= CICLO_MAXIMO_DIAS:
            raise serializers.ValidationError(
                f'El ciclo debe estar entre {CICLO_MINIMO_DIAS} y {CICLO_MAXIMO_DIAS} días. '
                f'Ningún cultivo de la asociación se cosecha en {value} días.'
            )
        return value

    # ------------------------------------------------------------------
    # Regla cruzada entre campos (soporta PATCH parcial)
    # ------------------------------------------------------------------
    def validate(self, attrs):
        """Regla 4: el arroz exige riego, y el café no admite sobre-densificación."""

        def valor(campo):
            if campo in attrs:
                return attrs[campo]
            return getattr(self.instance, campo, None)

        cultivo = valor('cultivo')
        riego = valor('riego_automatico')
        densidad = valor('plantas_por_hectarea')

        if cultivo == Parcela.Cultivo.ARROZ and riego is False:
            raise serializers.ValidationError({
                'riego_automatico': 'El arroz necesita lámina de agua permanente: una parcela '
                                    'de arroz no puede registrarse sin riego tecnificado.'
            })

        if cultivo == Parcela.Cultivo.CAFE and densidad and densidad > DENSIDAD_MAXIMA_CAFE:
            raise serializers.ValidationError({
                'plantas_por_hectarea': f'El café no admite más de {DENSIDAD_MAXIMA_CAFE} '
                                        f'plantas/ha; a mayor densidad cae el rendimiento por árbol.'
            })

        return attrs
