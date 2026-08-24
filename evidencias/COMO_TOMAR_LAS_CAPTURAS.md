# Cómo tomar las 6 capturas de evidencia

Las peticiones ya están armadas: solo hay que ejecutarlas y capturar la pantalla.

## 1. Deja el servidor corriendo

```bash
python manage.py runserver
```

Si la base está vacía: `python manage.py cargar_demo` (crea las 7 parcelas de ejemplo).

## 2. Importa la colección en Postman

`File → Import →` selecciona `evidencias/coleccion_postman.json`. Aparece la colección
**API Parcelas - Actividad 01 (Puentes)** con las 6 pruebas más 4 peticiones extra.
La variable `base_url` ya apunta a `http://127.0.0.1:8000/api/parcelas`.

## 3. Dale *Send* a cada petición y captura

En cada captura debe verse: **la URL**, **el body enviado** (en los POST/PATCH) y el
**código HTTP** de la respuesta (Postman lo muestra arriba a la derecha del panel de respuesta).
Guarda cada imagen con este nombre exacto en esta misma carpeta:

| Petición en Postman | Archivo | Se espera |
|---|---|---|
| Prueba 01 - Crear parcela valida | `prueba_01_crear_valido.png` | **201 Created** |
| Prueba 02 - Validaciones de dominio | `prueba_02_validaciones.png` | **400** con 4 mensajes |
| Prueba 03 - Busqueda por texto | `prueba_03_busqueda.png` | **200**, 2 resultados |
| Prueba 04 - Ordenamiento por area | `prueba_04_ordenamiento.png` | **200**, de mayor a menor |
| Prueba 05 - Endpoint personalizado | `prueba_05_endpoint_personalizado.png` | **200**, solo lo vencido |
| Prueba 06 - Actualizacion parcial | `prueba_06_actualizacion_parcial.png` | **200**, campo cambiado |

Sugerencia: captura también `Prueba 02b - Arroz sin riego` como
`prueba_02b_regla_cruzada.png`; es la regla de negocio más vistosa del dominio.

**Ojo con la Prueba 01:** el `codigo` es único. Si la envías dos veces, la segunda responde 400
por duplicado — cambia el valor a `PAR-012`, `PAR-013`, etc.

## Alternativa sin Postman: curl

```bash
bash evidencias/pruebas_curl.sh
```

Ejecuta las mismas 6 pruebas en la terminal mostrando URL, body y código HTTP; captura la
terminal. La salida de la corrida ya hecha quedó guardada en `salidas_curl.txt`.
