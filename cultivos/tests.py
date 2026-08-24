"""Pruebas automáticas que replican las 6 evidencias pedidas en la actividad."""

from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Parcela

URL = '/api/parcelas/'


class ParcelaAPITests(APITestCase):
    def setUp(self):
        ahora = timezone.now()
        Parcela.objects.create(
            codigo='PAR-001', nombre='La Esperanza Alta', responsable='Julián Puentes',
            cultivo='cafe', area_hectareas='3.50', plantas_por_hectarea=5000,
            ciclo_dias=240, riego_automatico=True, activa=True,
            fecha_siembra=ahora - timedelta(days=300),
        )
        Parcela.objects.create(
            codigo='PAR-002', nombre='El Roble Bajo', responsable='Marta Ocampo',
            cultivo='maiz', area_hectareas='12.00', plantas_por_hectarea=9000,
            ciclo_dias=120, riego_automatico=False, activa=True,
            fecha_siembra=ahora - timedelta(days=10),
        )

    # Prueba 1
    def test_crear_parcela_valida_retorna_201(self):
        payload = {
            'codigo': 'PAR-010', 'nombre': 'Las Palmas', 'responsable': 'Ana Ruiz',
            'cultivo': 'platano', 'area_hectareas': '4.25', 'plantas_por_hectarea': 1200,
            'ciclo_dias': 300, 'riego_automatico': True, 'activa': True,
            'fecha_siembra': (timezone.now() - timedelta(days=5)).isoformat(),
        }
        r = self.client.post(URL, payload, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.data['estado_cultivo'], 'en crecimiento')
        self.assertEqual(r.data['total_plantas'], 5100)

    # Prueba 2
    def test_validaciones_de_dominio_retornan_400(self):
        payload = {
            'codigo': 'LOTE9', 'nombre': 'Mini huerta', 'responsable': 'Pedro Díaz',
            'cultivo': 'arroz', 'area_hectareas': '0.10', 'plantas_por_hectarea': 50,
            'ciclo_dias': 150, 'riego_automatico': False, 'activa': True,
            'fecha_siembra': (timezone.now() + timedelta(days=90)).isoformat(),
        }
        r = self.client.post(URL, payload, format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ('codigo', 'area_hectareas', 'plantas_por_hectarea', 'fecha_siembra'):
            self.assertIn(campo, r.data)

    def test_arroz_sin_riego_es_rechazado(self):
        payload = {
            'codigo': 'PAR-020', 'nombre': 'Bajo Inundable', 'responsable': 'Luis Mora',
            'cultivo': 'arroz', 'area_hectareas': '8.00', 'plantas_por_hectarea': 2000,
            'ciclo_dias': 150, 'riego_automatico': False, 'activa': True,
            'fecha_siembra': timezone.now().isoformat(),
        }
        r = self.client.post(URL, payload, format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('riego_automatico', r.data)

    # Prueba 3
    def test_busqueda_filtra_por_texto(self):
        r = self.client.get(URL, {'search': 'esperanza'})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data['count'], 1)
        self.assertEqual(r.data['results'][0]['codigo'], 'PAR-001')

    # Prueba 4
    def test_ordenamiento_por_area(self):
        r = self.client.get(URL, {'ordering': '-area_hectareas'})
        areas = [item['area_hectareas'] for item in r.data['results']]
        self.assertEqual(areas, ['12.00', '3.50'])

    # Prueba 5
    def test_endpoint_listas_para_cosecha(self):
        r = self.client.get(URL + 'listas_para_cosecha/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data['count'], 1)
        self.assertEqual(r.data['results'][0]['codigo'], 'PAR-001')
        self.assertEqual(r.data['plantas_estimadas'], 17500)

    # Prueba 6
    def test_actualizacion_parcial(self):
        parcela = Parcela.objects.get(codigo='PAR-002')
        r = self.client.patch(f'{URL}{parcela.id}/', {'activa': False}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertFalse(r.data['activa'])
        self.assertEqual(r.data['estado_cultivo'], 'en descanso')

    def test_eliminar_retorna_204_y_luego_404(self):
        parcela = Parcela.objects.get(codigo='PAR-002')
        self.assertEqual(
            self.client.delete(f'{URL}{parcela.id}/').status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(
            self.client.get(f'{URL}{parcela.id}/').status_code,
            status.HTTP_404_NOT_FOUND,
        )
