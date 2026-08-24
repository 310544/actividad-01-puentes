#!/usr/bin/env bash
# Las 6 pruebas de la actividad, ejecutadas con curl contra el servidor local.
# Uso:  bash evidencias/pruebas_curl.sh      (con "python manage.py runserver" corriendo)
API="http://127.0.0.1:8000/api/parcelas"

titulo() { printf '\n\n===== %s =====\n' "$1"; }

titulo "PRUEBA 1 - Crear una parcela valida (se espera HTTP 201)"
echo "POST $API/"
curl -s -i -X POST "$API/" -H "Content-Type: application/json" -d '{
  "codigo": "PAR-010",
  "nombre": "Las Palmas del Llano",
  "responsable": "Ana Ruiz",
  "cultivo": "platano",
  "area_hectareas": "4.25",
  "plantas_por_hectarea": 1200,
  "ciclo_dias": 300,
  "riego_automatico": true,
  "activa": true,
  "fecha_siembra": "2026-08-10T07:30:00-05:00"
}'

titulo "PRUEBA 2 - Validaciones de dominio (se espera HTTP 400)"
echo "POST $API/  (codigo mal formado, area de 0.10 ha, 50 plantas/ha, siembra a 90 dias, arroz sin riego)"
curl -s -i -X POST "$API/" -H "Content-Type: application/json" -d '{
  "codigo": "LOTE9",
  "nombre": "Mini huerta",
  "responsable": "Pedro Diaz",
  "cultivo": "arroz",
  "area_hectareas": "0.10",
  "plantas_por_hectarea": 50,
  "ciclo_dias": 150,
  "riego_automatico": false,
  "activa": true,
  "fecha_siembra": "2026-11-30T08:00:00-05:00"
}'

titulo "PRUEBA 3 - Busqueda por texto (se espera solo las parcelas 'Esperanza')"
echo "GET $API/?search=esperanza"
curl -s -i "$API/?search=esperanza"

titulo "PRUEBA 4 - Ordenamiento por area descendente"
echo "GET $API/?ordering=-area_hectareas"
curl -s -i "$API/?ordering=-area_hectareas"

titulo "PRUEBA 5 - Endpoint personalizado: parcelas listas para cosecha"
echo "GET $API/listas_para_cosecha/"
curl -s -i "$API/listas_para_cosecha/"

titulo "PRUEBA 6 - Actualizacion parcial de un solo campo (se espera HTTP 200)"
echo "PATCH $API/2/   body: {\"plantas_por_hectarea\": 7500}"
curl -s -i -X PATCH "$API/2/" -H "Content-Type: application/json" -d '{"plantas_por_hectarea": 7500}'

printf '\n'
