# Cómo tomar las 6 capturas de evidencia

Las peticiones ya están armadas: solo hay que ejecutarlas de a una y capturar la pantalla.

## 1. Deja el servidor corriendo

En una terminal, dentro de la carpeta del proyecto:

```
python manage.py runserver
```

Si la base está vacía: `python manage.py cargar_demo` (crea las 7 parcelas de ejemplo).

## 2. Abre OTRA terminal en la carpeta del proyecto

La primera se queda ocupada con el servidor. En la segunda corres cada prueba.

## 3. Ejecuta una prueba y captura

Cada comando imprime el método, la URL, el body enviado y la respuesta completa con su
código HTTP. Después de cada uno, captura la pantalla y guarda el PNG en esta carpeta:

| Comando | Archivo de la captura | Se espera |
|---|---|---|
| `.\evidencias\prueba.ps1 1` | `prueba_01_crear_valido.png` | **201 Created** |
| `.\evidencias\prueba.ps1 2` | `prueba_02_validaciones.png` | **400** con 4 mensajes |
| `.\evidencias\prueba.ps1 3` | `prueba_03_busqueda.png` | **200**, 2 resultados |
| `.\evidencias\prueba.ps1 4` | `prueba_04_ordenamiento.png` | **200**, de mayor a menor área |
| `.\evidencias\prueba.ps1 5` | `prueba_05_endpoint_personalizado.png` | **200**, solo lo vencido |
| `.\evidencias\prueba.ps1 6` | `prueba_06_actualizacion_parcial.png` | **200**, campo cambiado |

Para capturar en Windows: **Win + Shift + S**, seleccionas la terminal, haces clic en el aviso
que sale abajo a la derecha y guardas con **Ctrl + S** usando el nombre exacto de la tabla.

Consejo: baja el tamaño de letra de la terminal con **Ctrl + rueda del mouse** para que la
URL, el body y la respuesta quepan en una sola pantalla.

**Ojo con la Prueba 1:** el `codigo` es único. Si la envías dos veces, la segunda responde 400
por duplicado — abre `evidencias/cuerpos/prueba_01.json` y cambia `PAR-011` por `PAR-012`.

## Alternativa: Postman

Si prefieres capturas de Postman (`winget install Postman.Postman` para instalarlo),
importa `evidencias/coleccion_postman.json` con `File → Import`. Trae las 6 pruebas más 4
peticiones extra y la variable `base_url` ya apuntando a `http://127.0.0.1:8000/api/parcelas`.

## Las 6 pruebas de una sola vez

```
bash evidencias/pruebas_curl.sh
```

Corre las 6 seguidas; sirve para revisar que todo responda, pero para las capturas es mejor
de a una. La salida de la corrida ya hecha quedó guardada en `salidas_curl.txt`.
