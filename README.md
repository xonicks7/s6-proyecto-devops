# Catálogo de Documentos – Proyecto DevOps (Set A · DEVPS1301 · Semana 6)

Solución web local para que una unidad administrativa consulte **una versión única y vigente** de sus documentos de consulta (procedimientos, formularios, reglamentos, instructivos y plantillas), en lugar de carpetas compartidas y archivos enviados por correo.

| Servicio | Tecnología | Función | Puerto |
|---|---|---|---|
| `frontend` | Nginx:alpine | Interfaz web del catálogo + proxy inverso hacia la API | `8080:80` (publicado) |
| `api` | Python 3.12 + Flask + Gunicorn | Datos simulados del catálogo: `/api/documentos`, `/api/categorias`, `/health` | `5000` (solo red interna) |

Flujo: **Navegador → frontend (Nginx) → api (Flask)**. Nginx llega a la API por el nombre de servicio `api` dentro de la red `s6-red-interna`; la API no se publica en el equipo anfitrión.

## 1. Requisitos

- Git
- Docker Desktop con Docker Compose v2 (`docker compose version`)
- Navegador web
- (Opcional, para pruebas unitarias fuera de Docker) Python 3.12

## 2. Estructura

```
s6-proyecto-devops/
├── frontend/
│   ├── src/              # index.html, app.js, styles.css
│   └── Dockerfile
├── api/
│   ├── src/              # app.py, requirements.txt, data/documentos.json
│   ├── tests/            # test_api.py, requirements-test.txt
│   └── Dockerfile
├── config/
│   └── nginx.conf        # proxy /api y /health -> http://api:5000
├── .github/workflows/
│   └── ci-pipeline.yml   # validar -> build -> test -> deploy simulado
├── compose.yaml
├── .env.example
├── .gitignore
├── README.md
└── evidencias/           # capturas del funcionamiento
```

## 3. Instalación y configuración

```bash
git clone https://github.com/<tu-usuario>/s6-proyecto-devops.git
cd s6-proyecto-devops
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
```

Edita `.env` si necesitas otro puerto (`FRONTEND_PORT`) o una clave local (`API_SECRET_KEY`). **Nunca subas `.env` al repositorio.**

## 4. Validar la configuración

```bash
docker compose config --quiet && echo "compose.yaml válido"
docker compose config          # muestra la configuración final con variables resueltas
```

## 5. Ejecución

```bash
docker compose up -d --build
docker compose ps              # ambos servicios deben aparecer (healthy)
```

Abre **http://localhost:8080**. Verás el estado del servicio (verde = OK) y la tabla de documentos con filtro por categoría.

## 6. Pruebas y verificación

```bash
# Endpoints a través del frontend (proxy Nginx)
curl http://localhost:8080/health
curl http://localhost:8080/api/documentos
curl "http://localhost:8080/api/documentos?categoria=Formularios"

# Comunicación interna por nombre de servicio
docker compose exec frontend wget -qO- http://api:5000/health

# La API NO debe responder directamente en el anfitrión (debe fallar)
curl --max-time 3 http://localhost:5000/health

# Estado de los healthchecks
docker inspect --format "{{.State.Health.Status}}" s6-api s6-frontend

# Pruebas unitarias (opcional, fuera de Docker)
cd api/tests && pip install -r requirements-test.txt && pytest -v
```

> En PowerShell usa `curl.exe` en vez de `curl` (o `Invoke-RestMethod`).

## 7. Logs y detención

```bash
docker compose logs api
docker compose logs frontend
docker compose logs -f          # seguimiento en vivo (Ctrl+C para salir)
docker compose down             # detención ordenada (contenedores y red)
docker compose down -v          # además elimina el volumen con nombre
```

## 8. Integración continua (GitHub Actions)

El workflow `.github/workflows/ci-pipeline.yml` se ejecuta en cada `push` y `pull_request` hacia `main` (y manualmente con *Run workflow*):

1. **Validar compose.yaml** – `docker compose config --quiet`.
2. **Build y Test** – pytest de la API, `docker compose build`, `up --wait`, pruebas de `/health`, `/api/documentos`, comunicación interna y no exposición del puerto 5000; logs y `down`.
3. **Deploy simulado** – solo en `push` a `main`; muestra los comandos de despliegue sin publicar en servidores externos.

## 9. Seguridad

- Las variables sensibles se leen desde `.env` (excluido en `.gitignore`); el repositorio solo contiene `.env.example` con **valores ficticios**.
- La API no publica puertos al anfitrión (`expose`, no `ports`).
- La imagen de la API se ejecuta con un usuario sin privilegios (`appuser`).
- El workflow usa `permissions: contents: read` (mínimo privilegio).
- El frontend escribe datos con `textContent` para evitar inyección de HTML.

## 10. Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `502 Bad Gateway` en `/api/...` | `proxy_pass` apunta a `localhost` o la API no está sana | Usar `http://api:5000` y revisar `docker compose logs api` |
| `port is already allocated` | El 8080 está ocupado | Cambiar `FRONTEND_PORT` en `.env` |
| `frontend` no arranca | Espera a que `api` esté `healthy` | `docker compose ps` y `docker compose logs api` |
