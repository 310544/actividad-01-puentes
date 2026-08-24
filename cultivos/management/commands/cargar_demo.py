"""Carga parcelas de ejemplo para poder probar la API sin inventar datos a mano.

Uso:  python manage.py cargar_demo
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from cultivos.models import Parcela

# (codigo, nombre, responsable, cultivo, area, densidad, ciclo, riego, activa, dias_desde_siembra)
PARCELAS = [
    ('PAR-001', 'La Esperanza Alta', 'Julián Puentes', 'cafe', '3.50', 5000, 240, True, True, 300),
    ('PAR-002', 'El Roble Bajo', 'Marta Ocampo', 'maiz', '12.00', 9000, 120, False, True, 10),
    ('PAR-003', 'Vega del Río', 'Luis Mora', 'arroz', '8.40', 2200, 150, True, True, 160),
    ('PAR-004', 'Alto de la Cruz', 'Ana Ruiz', 'papa', '2.75', 1800, 150, False, True, 20),
    ('PAR-005', 'La Esperanza Baja', 'Julián Puentes', 'aguacate', '6.00', 400, 1095, True, True, 400),
    ('PAR-006', 'Los Guaduales', 'Marta Ocampo', 'platano', '5.20', 1500, 300, False, True, 310),
    ('PAR-007', 'Descanso Norte', 'Pedro Díaz', 'maiz', '1.10', 9500, 120, False, False, 200),
]


class Command(BaseCommand):
    help = 'Crea (o repone) las parcelas de demostración de la asociación.'

    def handle(self, *args, **options):
        ahora = timezone.now()
        creadas = 0
        for codigo, nombre, responsable, cultivo, area, densidad, ciclo, riego, activa, dias in PARCELAS:
            _, nueva = Parcela.objects.update_or_create(
                codigo=codigo,
                defaults={
                    'nombre': nombre,
                    'responsable': responsable,
                    'cultivo': cultivo,
                    'area_hectareas': area,
                    'plantas_por_hectarea': densidad,
                    'ciclo_dias': ciclo,
                    'riego_automatico': riego,
                    'activa': activa,
                    'fecha_siembra': ahora - timedelta(days=dias),
                },
            )
            creadas += int(nueva)

        self.stdout.write(self.style.SUCCESS(
            f'Listo: {creadas} parcelas nuevas, {len(PARCELAS) - creadas} actualizadas.'
        ))
