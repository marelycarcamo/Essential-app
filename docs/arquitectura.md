# Arquitectura del Mentor

> Documento del sistema, no de la elección de proveedor. El porqué del modelo
> (`deepseek-flash` como principal, Gemini para embeddings) está en
> [`decision-arquitectura.md`](decision-arquitectura.md); las decisiones con fecha,
> en [`../decisiones.md`](../decisiones.md).

## Qué se construyó y con qué forma

Cuatro piezas con una frontera clara entre ellas. La frontera no es estética: es lo
que permite probar el comportamiento sin red y sin servidor, y cambiar cualquiera
de las dos puntas sin tocar el centro.

| Pieza | Archivo | Responsabilidad | Lo que **no** hace |
|---|---|---|---|
| Interfaz | `ui/app.py` | Mostrar dos pantallas: preguntar y revisar una entrega | No tiene claves, no abre el índice, no arma prompts |
| Transporte | `servicio/main.py` | Rutas, validación de borde, códigos de estado, formato único de error | No decide ni recupera nada |
| Decisión | `servicio/logica.py` | Orden de las operaciones, citas, guardas, costo, traza | No sabe que existe HTTP |
| Dominio | `src/evaluador.py` | Veredicto determinista de una entrega | No redacta ni habla con el modelo |

Debajo, el pipeline heredado del Gate 2: `indexar_corpus.py` (índice incremental),
`recuperacion.py` (contexto citado), `logging_rag.py` (traza y filtro),
`registro_prompts.py` (versionado), `grafo_supervision.py` (aprobación humana).

## Flujo 1 — una duda del alumno

```
alumno → POST /consulta {pregunta}
  ├─ transporte valida (Pydantic: 3–500 caracteres, no vacío)
  ├─ logica abre trace_id
  ├─ recuperar(corpus, pregunta, k=3)
  ├─ filtrar_documentos_sospechosos  ──(sin contexto limpio)──▶ "no tengo información suficiente"
  ├─ formatear_contexto → "[1] (archivo) texto" + mapa de citas
  ├─ prompt versionado (huella registrada) → deepseek-flash
  ├─ verificar_citas(respuesta, mapa)      ← ¿cita algo que no existe?
  ├─ parece_solucion(respuesta)            ← ¿entregó la fórmula?
  └─ respuesta + citas + problemas + trace_id + costo
```

Dos guardas después de generar, no antes: el prompt **pide** no resolver, el código
**verifica** que se cumplió. Ninguna de las dos bloquea la respuesta; ambas dejan
constancia en la traza, que es el criterio heredado del Gate 2 (informar, no
esconder).

## Flujo 2 — evaluar una entrega

```
alumno → POST /evaluar (archivo .xlsx ≤ 2 MB)
  ├─ transporte: extensión, tamaño, ceros → temporal que se borra al responder
  ├─ evaluador (código, sin modelo):
  │    lee el .xlsx dos veces (fórmula y valor cacheado)
  │    recalcula los totales desde la tabla de la propia entrega
  │    criterio 1 hay fórmula · criterio 2 valor · criterio 3 referencia
  │    → diagnóstico: correcto | valor_pegado_a_mano | error_de_referencia |
  │                    valor_no_verificable
  ├─ recuperar(rúbrica) → contexto citado
  ├─ prompt de retroalimentación con el veredicto YA cerrado → deepseek-flash
  └─ veredicto + explicación + retroalimentación + trace_id + costo
```

**El orden es la decisión de arquitectura (D-07).** El modelo recibe el veredicto
hecho y solo lo redacta. Si el proveedor falla, la respuesta sale sin
retroalimentación pero con la corrección intacta; si el modelo alucina, no puede
cambiar un criterio. Un sistema donde el modelo decide el veredicto no se puede
auditar: no hay regla que mostrar para justificar un diagnóstico.

## Contratos

- **Entrada**: `PeticionDuda` valida largo y contenido; los modelos viven en
  `servicio/modelos.py` para que la regla se aplique en toda ruta que los use.
- **Salida**: `RespuestaDuda` y `RespuestaEvaluacion` incluyen siempre `trace_id`,
  `huella_prompt` y `modelo`: sin esos tres datos una respuesta no es auditable.
- **Error**: una sola forma, `{"error", "detalle", "trace_id"}`, también para los
  errores de validación que FastAPI devolvería con otro formato por defecto. Un
  cliente que a veces recibe una cadena y a veces un objeto obliga a adivinar.

## Despliegue

| Servicio | Puerto | Imagen | Depende de |
|---|---|---|---|
| `api` | 8000 | `Dockerfile` | índice reconstruido al arrancar |
| `ui` | 8080 | `Dockerfile.ui` | `api` en estado *healthy* (`depends_on`) |

La interfaz llama a `http://api:8000`, el nombre interno del servicio: dentro del
contenedor de la interfaz, `localhost` es la interfaz misma. El healthcheck usa el
propio Python (la imagen `slim` no trae `curl`), y el índice se monta como volumen
para no volver a embeber el corpus en cada reinicio.

Los dos caches que muerden en contenedor están tratados en el Dockerfile: el de
Chroma (`XDG_CACHE_HOME`, decisión D-04 — sin él el error que aparece habla de la
base de datos cuando el problema es un permiso de carpeta) y el secreto, que entra
por `env_file` y nunca por la imagen.

## Dónde vive el estado (y por qué no hay base de datos)

- **Índice vectorial**: en `vectorstore/`, en disco, fuera de git y fuera de la
  imagen. Se reconstruye con un comando.
- **Prompts**: en `docs/registro_prompts.json`, con huella por versión.
- **Entregas de alumnos**: en ninguna parte. Se procesan en un temporal que se
  borra al responder. La base de datos se omite a propósito: no hay historial de
  alumnos que guardar, porque el MVP no recuerda entre sesiones
  (`docs/definicion-proyecto.md`).

## Atributos, medidos y no medidos

| Atributo | Estado |
|---|---|
| Costo por consulta | **medido**: US$ 0,000472 en la corrida del 2026-12-12 |
| Determinismo de la corrección | **verificado**: 10 de 10 contra la corrección manual |
| Latencia por consulta | **no medida** en este proyecto; el Gate 2 midió latencias del proveedor y no se trasladan |
| Recuperación (recall@k) | **pendiente**: exige el set de preguntas etiquetadas |
| Concurrencia y carga | fuera de alcance (no hay despliegue productivo) |

Declarar lo no medido es parte de la arquitectura: un número que no se midió no se
escribe.
