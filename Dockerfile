# Imagen del Mentor: el servicio empaquetado para que funcione en cualquier equipo.
#
# Las cuatro reglas que la hacen una imagen bien hecha, y por qué:
#
# 1. **Base con versión fija.** `python:latest` deja de ser la misma imagen mañana.
# 2. **Dependencias antes del código.** La capa de `pip install` se reutiliza
#    mientras el código cambie; si el código va primero, cada cambio reinstala todo.
# 3. **Usuario sin privilegios.** Si el servicio se compromete, el atacante hereda
#    los permisos del proceso. `root` dentro del contenedor es un mal regalo.
# 4. **Comprobación de salud.** Docker puede decir si el servicio está sano, no solo
#    si el proceso sigue vivo.
#
# Qué se copia y qué no
# ---------------------
# Se copian las carpetas concretas que el servicio necesita: `servicio/`, `src/`,
# `corpus/` y los módulos de la raíz que importa. Nada de `COPY . .`: esa línea es
# el camino más corto para que un `.env` o un `.git` terminen dentro de la imagen.
#
# Las claves no van acá
# ---------------------
# No hay ninguna clave en este archivo, ni con `ENV` ni con `ARG`. El servicio
# arranca sin ellas (el índice se construye en la primera consulta) y se le pasan
# al contenedor desde fuera.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    XDG_CACHE_HOME=/app/.cache \
    ANONYMIZED_TELEMETRY=FALSE

WORKDIR /app

# 1) Dependencias: esta capa solo se reconstruye si cambia requirements.txt.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2) Código: solo lo que el servicio necesita para correr.
COPY servicio/ servicio/
COPY src/ src/
COPY corpus/ corpus/
COPY prompts_mentor.py indexar_corpus.py recuperacion.py logging_rag.py registro_prompts.py ./

# Chroma escribe el índice en /app/vectorstore y su cache en /app/.cache. El
# volumen nombrado se crea vacío y hereda el dueño de esta carpeta; si no existe
# acá, Docker lo crea como root y el proceso (uid 10001) no puede abrir la base:
# `error returned from database: (code: 14) unable to open database file`.
RUN mkdir -p /app/.cache /app/vectorstore && chmod -R 777 /app/.cache

# 3) Usuario sin privilegios.
RUN useradd --create-home --uid 10001 mentor && chown -R mentor:mentor /app
USER mentor

EXPOSE 8000

# 4) Comprobación de salud contra el endpoint real del servicio.
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud', timeout=3)"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
