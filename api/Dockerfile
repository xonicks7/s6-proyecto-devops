# Imagen de la API del catálogo de documentos (Python Flask)
FROM python:3.12-slim

# Evita archivos .pyc y fuerza logs sin buffer (se ven al instante en docker logs)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 1) Dependencias primero para aprovechar la caché de capas
COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2) Código fuente y datos simulados
COPY src/ .

# 3) Usuario sin privilegios (buena práctica de seguridad)
RUN useradd --create-home --uid 10001 appuser
USER appuser

# Puerto interno: solo visible dentro de la red de Docker Compose
EXPOSE 5000

# Healthcheck propio de la imagen (Compose lo puede sobrescribir)
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health').status==200 else 1)"

# Servidor WSGI de producción en lugar del servidor de desarrollo de Flask
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
