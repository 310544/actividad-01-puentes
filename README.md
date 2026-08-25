# API de Parcelas de Cultivo

**Actividad 01 — Arquitectura de Software Moderna con Microservicios (Uniminuto), Semana 02.**
API REST construida con Django 5.2 + Django REST Framework sobre el dominio agrícola.

## Dominio: `Parcela`

Una **parcela** es una porción delimitada de tierra dentro de una finca, sembrada con un único
cultivo y con un agricultor responsable. La usaría una asociación de pequeños productores para
saber cuánta tierra tiene sembrada, con qué densidad, quién responde por cada lote y —lo más
importante— **cuándo cada lote llega a su punto de cosecha**. El campo que manda es el tiempo:
`fecha_siembra + ciclo_dias`. La especificación completa está en [DOMINIO.md](DOMINIO.md).

12 campos: `codigo`, `nombre`, `responsable`, `cultivo` (choices), `area_hectareas` (decimal),
`plantas_por_hectarea` (entero), `ciclo_dias` (entero), `riego_automatico` (booleano),
`activa` (booleano), `fecha_siembra` (fecha/hora) y las marcas `created_at` / `updated_at`.

## Reglas de negocio implementadas en el serializer

1. **Área explotable (`validate_area_hectareas`)** — entre `0.25` y `500` hectáreas. Menos de un
   cuarto de hectárea es huerta casera; más de 500 ha no es un pequeño productor.
2. **Densidad agronómica (`validate_plantas_por_hectarea`)** — entre `400` y `12000` plantas/ha.
   Por debajo se desaprovecha el suelo, por encima las plantas compiten por luz y nutrientes.
3. **Fecha de siembra realista (`validate_fecha_siembra`)** — no se programa una siembra a más de
   30 días vista ni se registra una de hace más de 2 años (ese ciclo ya debió cerrarse).
4. *(Extra)* **Código catastral `PAR-###`** (`validate_codigo`), **nombre de al menos 3 caracteres**
   (`validate_nombre`) y **ciclo entre 30 y 2000 días**.
5. *(Extra, regla cruzada en `validate`)* — **el arroz exige riego tecnificado** y el **café no
   admite más de 6000 plantas/ha**.

Campos calculados (`SerializerMethodField`): `estado_cultivo` (semáforo: *en descanso*, *siembra
programada*, *en crecimiento*, *próxima a cosecha*, *lista para cosecha*, *cosecha atrasada*),
`dias_para_cosecha` y `total_plantas` (área × densidad).

## Endpoint personalizado

`GET /api/parcelas/listas_para_cosecha/` — devuelve solo las parcelas **activas** cuyo punto de
cosecha (`fecha_siembra + ciclo_dias`) ya se cumplió, de la más atrasada a la más reciente, con
`count`, `hectareas_totales`, `plantas_estimadas` y `results`. **Por qué importa:** responde la
única pregunta que un agricultor hace todos los días — *¿qué tengo que cosechar ya?* Una parcela
que se pasa de su ciclo pierde calidad y precio, así que este listado es la alerta operativa del
sistema. Un lote en descanso nunca aparece, aunque su fecha esté vencida.

Endpoint adicional: `GET /api/parcelas/resumen_por_cultivo/` (hectáreas y parcelas por cultivo).

## Cómo levantar el proyecto

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Opcional: `python manage.py cargar_demo` carga 7 parcelas de ejemplo, y
`python manage.py test cultivos` corre las 8 pruebas automáticas que replican las evidencias.

## Endpoints

| Método | Ruta | Qué hace |
|---|---|---|
| GET / POST | `/api/parcelas/` | Lista paginada (20) / crea una parcela |
| GET / PUT / PATCH / DELETE | `/api/parcelas/{id}/` | Detalle, reemplazo, actualización parcial, borrado |
| GET | `/api/parcelas/?search=` | Busca en `nombre`, `responsable` y `codigo` |
| GET | `/api/parcelas/?ordering=` | Ordena por `area_hectareas`, `plantas_por_hectarea`, `ciclo_dias`, `fecha_siembra`, `created_at` |
| GET | `/api/parcelas/?cultivo=&activa=&riego_automatico=` | Filtros exactos (django-filter) |
| GET | `/api/parcelas/listas_para_cosecha/` | Endpoint personalizado principal |
| GET | `/api/parcelas/resumen_por_cultivo/` | Endpoint personalizado adicional |

## Evidencias

En [`evidencias/`](evidencias/) están las 6 capturas, la salida real de `curl`
([`salidas_curl.txt`](evidencias/salidas_curl.txt)), el script que la genera
([`pruebas_curl.sh`](evidencias/pruebas_curl.sh)) y la colección de Postman
([`coleccion_postman.json`](evidencias/coleccion_postman.json)) con las 6 peticiones listas.
