# Mi dominio

**Entidad principal:** `Parcela` (parcela de cultivo agrícola)

**Descripción:** Una parcela es una porción delimitada de tierra dentro de una finca que
está sembrada con un único cultivo y tiene un responsable a cargo. El sistema lo usaría una
asociación de pequeños productores para saber cuánta tierra tiene sembrada, con qué densidad,
quién responde por cada lote y —sobre todo— cuándo cada parcela llega a su punto de cosecha.
No es un catálogo de productos: aquí el tiempo (fecha de siembra + ciclo del cultivo) es el
dato que manda, porque una parcela que pasa su fecha de cosecha empieza a perder producto.

**Campos:**

| Campo | Tipo Django | Restricciones de negocio |
|---|---|---|
| `codigo` | CharField(max_length=12, unique=True) | Obligatorio y único. Formato `PAR-###` (ej: `PAR-014`) |
| `nombre` | CharField(max_length=120) | Obligatorio, mínimo 3 caracteres |
| `responsable` | CharField(max_length=120) | Obligatorio, nombre del agricultor a cargo |
| `cultivo` | CharField(max_length=20, choices) | Uno de: `maiz`, `cafe`, `papa`, `arroz`, `aguacate`, `platano` |
| `area_hectareas` | DecimalField(max_digits=6, decimal_places=2) | Entre 0.25 ha (mínimo explotable) y 500 ha |
| `plantas_por_hectarea` | PositiveIntegerField | Densidad entre 400 y 12000 plantas/ha |
| `ciclo_dias` | PositiveIntegerField(default=120) | Días desde la siembra hasta la cosecha (30 a 2000) |
| `riego_automatico` | BooleanField(default=False) | Indica si la parcela tiene riego tecnificado |
| `activa` | BooleanField(default=True) | Una parcela inactiva está en descanso (barbecho) |
| `fecha_siembra` | DateTimeField | No puede estar más de 30 días en el futuro ni más de 2 años en el pasado |
| `created_at` | DateTimeField(auto_now_add=True) | Solo lectura |
| `updated_at` | DateTimeField(auto_now=True) | Solo lectura |

**Reglas de negocio:**

1. **Área explotable:** el área debe estar entre 0.25 y 500 hectáreas. Menos de un cuarto de
   hectárea no se registra como parcela productiva (es huerta casera) y más de 500 ha no
   corresponde a un pequeño productor de la asociación.
2. **Densidad agronómica válida:** las plantas por hectárea deben estar entre 400 y 12000.
   Por debajo se desaprovecha el suelo, por encima las plantas compiten por luz y nutrientes.
   Además, el café no admite más de 6000 plantas/ha (densidad máxima recomendada por la FNC).
3. **Fecha de siembra realista:** no se aceptan siembras programadas a más de 30 días vista
   (no hay planeación confiable más allá de un mes) ni siembras con más de 2 años de
   antigüedad (ese lote ya debió cosecharse y cerrarse).
4. **Regla cruzada — arroz exige riego:** una parcela de arroz sin `riego_automatico` es
   inviable; el arroz necesita lámina de agua permanente, así que el serializer la rechaza.

**Endpoint personalizado que voy a agregar:** `GET /api/parcelas/listas_para_cosecha/`

**Qué hace ese endpoint:** devuelve únicamente las parcelas **activas** cuya
`fecha_siembra + ciclo_dias` ya se cumplió (es decir, que llegaron o pasaron su punto de
cosecha), ordenadas de la más atrasada a la más reciente. La respuesta trae
`count`, `hectareas_totales`, `plantas_estimadas` y `results`. Es el endpoint más
relevante del dominio porque responde la única pregunta que un agricultor hace todos los
días: *¿qué tengo que cosechar ya?* Una parcela que se pasa de su ciclo pierde calidad y
precio, así que este listado es la alerta operativa del sistema.

**Endpoint personalizado adicional:** `GET /api/parcelas/resumen_por_cultivo/` — agrega
hectáreas y número de parcelas por tipo de cultivo, para ver la composición de la asociación.
