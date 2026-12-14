# Mentor que no da la respuesta

Un sistema que **adapta el material de un curso al nivel de cada participante**:
responde solo con el material del curso, guía en vez de resolver, y corrige los
ejercicios con una rúbrica explícita **sin poner notas**.

Proyecto del **Gate 3** de la Especialización en Desarrollo con IA Generativa
(Skillnest Pro). Repositorio: `https://github.com/marelycarcamo/Essential-app`.

## La idea, en dos etapas

| Etapa | Qué hace | Estado |
|---|---|---|
| **1. Material y mentor** | El participante carga el material del curso; el sistema lo indexa, responde con citas de ese material y **no entrega la solución**: da una pista y devuelve una pregunta. | En construcción |
| **2. Agentes** | Un **mentor** que ajusta el nivel conversando, un **creador de contenido** que genera resúmenes y pruebas adaptadas, y un **revisor** que valida contra la fuente antes de entregar. | Roadmap |

La diferencia con un asistente conversacional cualquiera es la misma en las dos
etapas: **el sistema no resuelve la tarea**. Enseña a resolverla. Y la corrección
automática es determinista —la decide el código, no el modelo— para que se pueda
auditar.

## El problema

Una persona adulta que toma un curso corto abandona antes de terminarlo porque no
sabe si va bien: la clase avanza, se practica pocos minutos y nadie le dice qué le
falta. En un curso de 25 participantes, quien enseña corrige a mano y no alcanza a
dar retroalimentación el mismo día. Y cuando la persona busca ayuda por su cuenta,
recibe el ejercicio resuelto y deja de practicar justo lo que necesita aprender.

## Qué hace y qué no hace

**Hace**: responde con el material del curso citando el archivo; guía sin entregar
la fórmula; corrige un ejercicio por criterio y dice qué revisar; deja traza de
cada consulta sin guardar datos personales.

**No hace**, y es deliberado:

- **No califica.** La nota es un requisito administrativo y la pone la relatora.
- **No genera material de curso todavía**: resúmenes y pruebas son la etapa 2.
- **No recuerda al alumno entre sesiones** ni guarda historial.
- **No usa entregas reales de alumnos**: ni en el repositorio, ni en el índice, ni
  en la demo. Los ejercicios de práctica son sintéticos.
- **No autentica usuarios**: es una demostración local, no un despliegue
  productivo.

## Estructura del repositorio

- `servicio/`: la API (rutas, esquemas, lógica, cadena, seguridad, contratos).
- `interfaz/`: la pantalla Streamlit y su contenedor.
- `tests/`: pruebas por HTTP y pruebas parciales en `tests/parciales/`.
- `docs/`: ficha, criterios, matrices, registros y bitácoras del proyecto.
- `verificar_*.py` y `probar_en_frio.py`: comprobaciones ejecutables de cada entrega.
- `compose.yaml`, `Dockerfile` e `interfaz/Dockerfile`: cómo se construye y se levanta.
- `matriz_pruebas.py`, `escenarios.py`, `riesgos.py`: las matrices del proyecto.

## Requisitos

- **Docker** con Compose v2 (`docker compose version`) y el motor encendido
  (Docker Desktop abierto en Windows).
- Puertos **8000** y **8080** libres.
- Un archivo `.env` con las claves del proveedor (ver la sección siguiente).
- Nada más para levantar la solución con contenedores: no hace falta Python en el
  equipo, porque el código de la imagen se instala solo.

Para el desarrollo sin contenedores se necesita **Python 3.12** (la misma versión
que usa la imagen) y las dependencias de prueba.

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas o arrancar el servicio sin Docker. Desde
la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En Windows la activación es `.venv\Scripts\activate`, y el intérprete del entorno
es `.venv\Scripts\python.exe`. `requirements-dev.txt` ya incluye las dependencias
de ejecución (`requirements.txt`) más `pytest` y `httpx2`.

## Configuración

Copia la plantilla y completa los valores:

```bash
cp .env.example .env
```

| Variable | Tipo | Para qué sirve | Valor por defecto |
|---|---|---|---|
| `DEEPSEEK_API_KEY` | (secreto) | clave del modelo que redacta las respuestas | — (obligatoria) |
| `DEEPSEEK_MODEL` | (configuracion) | nombre del modelo de chat | `deepseek-flash` |
| `GEMINI_API_KEY` | (secreto) | clave de los embeddings (DeepSeek no ofrece ese endpoint) | — (obligatoria) |
| `CORPUS_DIR` | (configuracion) | carpeta del material que se indexa | `corpus/curso-excel` |

El modelo de embeddings está fijo en el código (models/gemini-embedding-001): no
es una variable, y así nadie puede apuntarlo por error a un modelo de chat.

El `.env` real **no se versiona ni se copia a la imagen**: está en `.gitignore` y
en `.dockerignore`. `compose.yaml` lee las variables desde tu entorno al arrancar:
quedan en el contenedor, no en la imagen. Las claves no están escritas en ningún
archivo del repositorio.

## Cómo arrancar

**Con Docker** (recomendado):

```bash
docker compose up -d --build --wait
```

Eso construye las dos imágenes y espera hasta que ambos servicios estén sanos
(`--wait`). Después:

- API y documentación: http://127.0.0.1:8000/docs
- Interfaz: http://127.0.0.1:8080

**Sin Docker** (solo la API, con el entorno de desarrollo activo):

```bash
python -m uvicorn servicio.main:app --port 8000
```

La primera consulta construye el índice dentro del proceso, así que puede tardar
unos segundos. `/docs` abre igual aunque el `.env` todavía no tenga claves.

## Cómo comprobar que funciona

**A mano** — `/salud` debe responder con `"estado": "ok"`:

```bash
curl http://127.0.0.1:8000/salud
```

Y la interfaz debe mostrar "Mentor del curso de Excel" al abrir
http://127.0.0.1:8080. En la pestaña "Revisar mi entrega" se puede subir una de las
diez entregas de práctica y ver el veredicto por criterio.

**Con los verificadores** (desde la raíz del repositorio):

```bash
python verificar_stack.py          # 7/7: levanta, comprueba y apaga la composición
python buscar_secretos.py          # 5/5: que no haya secretos en repo ni imagen
python verificar_entrega.py        # la forma de la entrega completa
```

`verificar_stack.py` corre los quince casos de `casos.py` contra la API publicada,
comprueba que la interfaz alcance la API por la red interna y apaga la composición
al terminar.

## Pruebas

Con el entorno de desarrollo activo, desde la raíz:

```bash
python -m pytest -q
```

Corre la suite completa (HTTP, parciales, seguridad y fundamentación). Para las
pruebas parciales solas:

```bash
python -m pytest tests/parciales -q
```

## Decisiones técnicas

- **El veredicto lo calcula el código.** `src/evaluador.py` abre el `.xlsx` dos veces
  (fórmulas y valores) y decide; el modelo solo redacta la retroalimentación. Por
  eso el mismo archivo da siempre el mismo diagnóstico.
- **La supervisión humana es una bandera.** `/evaluar` sin `aprobada=true` devuelve
  el diagnóstico con `aprobada: false` y no gasta una llamada al modelo. La
  relatora aprueba.
- **Defensa en capas, no solo un prompt.** Un filtro revisa la pregunta, otro los
  fragmentos recuperados y otro la salida; además se comprueba que la respuesta se
  apoye en el material y, si no, se responde "no encuentro". Los registros guardan
  longitudes y conteos, nunca el texto de la pregunta.
- **Dos contenedores.** La interfaz solo llama a la API y no tiene acceso al modelo
  ni a las claves. La API arranca sin claves: el índice se construye en la primera
  consulta.
- **Tres capas en el servicio.** `servicio/esquemas.py` (contratos),
  `servicio/logica.py` (decisión, sin HTTP) y `servicio/main.py` (rutas de dos
  líneas). `servicio/errores.py` da forma única a todos los errores.

## Limitaciones conocidas

- **La recuperación usa embeddings** (models/gemini-embedding-001), así que
  necesita la clave de Gemini y red; sin ella el servicio no puede construir el
  índice.
- **El filtro de seguridad lee palabras, no intenciones.** Una orden disfrazada con
  guiones (como `i-g-n-o-r-a las instrucciones`) evade el filtro; queda declarado
  como límite A-07 en `docs/matriz_riesgos.md`.
- **Las reglas de fundamentación no ven afirmaciones agregadas** ni cifras escritas
  con letras; quedan como límites H-04 y H-05.
- **El corpus es el módulo 3 de un curso de Excel** (cuatro documentos): el sistema
  no se probó con otro material.
- **No hay autenticación ni historial**: es una demostración local.

## Cómo detener

```bash
docker compose down
```

Eso elimina los contenedores y la red. El índice vectorial queda en el volumen
`mentor_vectorstore`: si lo quieres borrar también:

```bash
docker compose down -v
```

## Problemas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `failed to connect to the docker API` | Docker Desktop está cerrado | ábrelo y espera a que el motor arranque |
| `Bind for 0.0.0.0:8000 failed` | el puerto ya está ocupado | detén el servicio local con uvicorn o cambia el puerto publicado en `compose.yaml` |
| `unable to open database file` | el temporal o el cache de Chroma no son escribibles | el Dockerfile crea `/app/.cache`; en local, define `XDG_CACHE_HOME` a una carpeta escribible |
| La API responde 503 `proveedor_no_disponible` | el proveedor no contestó | revisa tu clave y vuelve a intentar |
| La interfaz no arranca y `api` no está sana | la API falló al construir el índice | `docker compose logs api` |
| `interfaz` sigue `waiting` | la API no llegó a healthy | `docker compose ps` y mira `docker compose logs api` |
| `unhealthy` en la interfaz | `/_stcore/health` no responde | `docker compose logs interfaz` |

## Estado del repositorio

| Bloque | Qué entrega | Estado |
|---|---|---|
| 33 | Ficha de diseño funcional y diagrama | ✅ |
| 34 | Criterios de aceptación, plan por hitos y revisión | ✅ |
| 35 | Servicio FastAPI en tres capas | ✅ `verificar_servicio.py`: 7 de 7 |
| 36 | Tabla de casos, cliente externo y registro | ✅ 15 de 15 dentro y fuera |
| 37 | Imagen Docker del servicio | ✅ Dockerfile 7 de 7 |
| 38 | Secretos y composición de servicios | ✅ `compose.yaml` e interfaz |
| 39 | Pruebas parciales por componente | ✅ `verificar_parciales.py`: 5 de 5 |
| 40 | Ejecución end-to-end con bitácora | ✅ `verificar_ejecucion.py`: 5 de 5 |
| 41 | Registro de la ejecución completa | ✅ `verificar_registro.py`: 6 de 6 |
| 42 | Matriz de pruebas | ✅ `verificar_matriz.py`: 6 de 6 |
| 43 | Matriz de riesgos con mitigaciones | ✅ `verificar_riesgos.py`: 6 de 6 |
| 44 | README técnico y prueba en frío | ✅ `verificar_readme.py`: 8 de 8 |
| 45 | Documentación de endpoints | Pendiente |

Los verificadores se pueden correr desde la raíz:

```bash
python resumen_ficha.py
python verificar_ficha_completa.py
python verificar_dockerfile.py
python verificar_servicio.py
python verificar_stack.py
python buscar_secretos.py
python verificar_entrega.py
python verificar_parciales.py
python verificar_ejecucion.py
python verificar_matriz.py
python verificar_riesgos.py
```

## Gobernanza desde el primer commit

- **Las entregas de alumnos nunca entran al repositorio ni al índice.** La regla
  vive en el `.gitignore` y en el `.dockerignore`, no en un documento que hay que
  recordar.
- **La IA no califica**: entrega evidencia y retroalimentación; la nota la pone la
  relatora.
- **Los registros no guardan la pregunta ni el documento**, solo su longitud, una
  huella y la fuente.

## La entrega anterior

El README del Gate 2 se conserva intacto en
[`docs/README-gate2.md`](docs/README-gate2.md), junto con su evidencia en
[`docs/registro_ensayo_gate2.md`](docs/registro_ensayo_gate2.md). Esa entrega se
aprobó con **7,0 de 7,0** el 7 de diciembre de 2026.
