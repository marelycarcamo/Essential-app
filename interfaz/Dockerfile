# Imagen de la interfaz (Streamlit).
#
# La interfaz no tiene claves ni abre el índice: habla con la API por HTTP, usando
# el nombre del servicio (`http://api:8000`) que Compose resuelve en la red interna.
# Por eso esta imagen no lleva ninguna variable de secreto.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dependencias antes del código: la capa del pip se reutiliza mientras cambie app.py.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

RUN useradd --create-home --uid 10002 interfaz && chown -R interfaz:interfaz /app
USER interfaz

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8080/_stcore/health', timeout=3)"

CMD ["streamlit", "run", "app.py", \
     "--server.port=8080", \
     "--server.address=0.0.0.0", \
     "--server.headless=true", \
     "--browser.gatherUsageStats=false"]
