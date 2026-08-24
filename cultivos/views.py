"""Vistas de la API de parcelas: CRUD completo + acciones propias del dominio agrícola."""

from decimal import Decimal

from django.db.models import Count, Sum
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Parcela
from .serializers import ParcelaSerializer


class ParcelaViewSet(viewsets.ModelViewSet):
    """CRUD de parcelas + búsqueda, ordenamiento, filtros y dos reportes del dominio."""

    queryset = Parcela.objects.all()
    serializer_class = ParcelaSerializer

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    # Filtros exactos: /api/parcelas/?cultivo=cafe&activa=true
    filterset_fields = ['cultivo', 'activa', 'riego_automatico']
    # Búsqueda de texto: /api/parcelas/?search=esperanza
    search_fields = ['nombre', 'responsable', 'codigo']
    # Ordenamiento: /api/parcelas/?ordering=-area_hectareas
    ordering_fields = [
        'area_hectareas',
        'plantas_por_hectarea',
        'ciclo_dias',
        'fecha_siembra',
        'created_at',
    ]
    ordering = ['fecha_siembra']

    # ------------------------------------------------------------------
    # Endpoint personalizado principal
    # GET /api/parcelas/listas_para_cosecha/
    # ------------------------------------------------------------------
    @action(detail=False, methods=['get'], url_path='listas_para_cosecha')
    def listas_para_cosecha(self, request):
        """Parcelas activas que ya llegaron (o pasaron) su punto de cosecha.

        Es la alerta operativa del sistema: una parcela que se pasa de su ciclo pierde
        calidad y precio, así que se listan de la más atrasada a la más reciente.
        El punto de cosecha es fecha_siembra + ciclo_dias; se evalúa con la propiedad
        `fecha_cosecha` del modelo porque SQLite no permite operar días contra fechas
        dentro del ORM. Acepta además los filtros normales (?cultivo=cafe, ?search=...).
        """
        ahora = timezone.now()
        candidatas = self.filter_queryset(self.get_queryset()).filter(activa=True)
        parcelas = sorted(
            (p for p in candidatas if p.fecha_cosecha <= ahora),
            key=lambda p: p.fecha_cosecha,
        )

        hectareas = sum((Decimal(p.area_hectareas) for p in parcelas), Decimal('0'))
        plantas = sum(p.total_plantas for p in parcelas)
        serializer = self.get_serializer(parcelas, many=True)

        return Response({
            'count': len(parcelas),
            'hectareas_totales': hectareas,
            'plantas_estimadas': plantas,
            'consultado_el': ahora,
            'results': serializer.data,
        })

    # ------------------------------------------------------------------
    # Endpoint personalizado adicional
    # GET /api/parcelas/resumen_por_cultivo/
    # ------------------------------------------------------------------
    @action(detail=False, methods=['get'], url_path='resumen_por_cultivo')
    def resumen_por_cultivo(self, request):
        """Composición de la asociación: parcelas y hectáreas agrupadas por cultivo."""
        etiquetas = dict(Parcela.Cultivo.choices)
        filas = (
            self.get_queryset()
            .values('cultivo')
            .annotate(parcelas=Count('id'), hectareas=Sum('area_hectareas'))
            .order_by('-hectareas')
        )

        results = [
            {
                'cultivo': fila['cultivo'],
                'cultivo_nombre': etiquetas.get(fila['cultivo'], fila['cultivo']),
                'parcelas': fila['parcelas'],
                'hectareas': fila['hectareas'],
            }
            for fila in filas
        ]

        return Response({
            'count': len(results),
            'hectareas_totales': sum((r['hectareas'] or Decimal('0')) for r in results),
            'results': results,
        })
