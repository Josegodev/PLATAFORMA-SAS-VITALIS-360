# Despliegue Railway + Vercel

Este MVP usa backend FastAPI en Railway, frontend Vite en Vercel y SQLite persistido con volumen Railway.

## Backend Railway

Configura un servicio Railway desde el repositorio GitHub.

- Root directory: `backend`
- Builder: Dockerfile
- Healthcheck path: `/healthz`
- Volume mount path: `/data`
- Runtime port: Railway variable `PORT`

Variables de entorno Railway:

```text
VITALIS_DB_PATH=/data/vitalis.db
VITALIS_ALLOWED_ORIGINS=https://TU-FRONTEND.vercel.app
```

El volumen `/data` es obligatorio si quieres conservar `vitalis.db` entre redeploys.

Endpoints de verificacion:

```text
https://TU-BACKEND.railway.app/healthz
https://TU-BACKEND.railway.app/readyz
https://TU-BACKEND.railway.app/docs
```

## Frontend Vercel

Configura un proyecto Vercel desde el mismo repositorio GitHub.

- Root directory: `frontend`
- Framework preset: Vite
- Install command: `npm install`
- Build command: `npm run build`
- Output directory: `dist`

Variable de entorno Vercel:

```text
VITE_API_BASE_URL=https://TU-BACKEND.railway.app
```

## Orden Recomendado

1. Despliega backend en Railway.
2. Crea y monta volumen Railway en `/data`.
3. Configura `VITALIS_DB_PATH=/data/vitalis.db`.
4. Copia la URL publica del backend Railway.
5. Despliega frontend en Vercel con `VITE_API_BASE_URL` apuntando al backend.
6. Copia la URL publica del frontend Vercel.
7. Actualiza Railway con `VITALIS_ALLOWED_ORIGINS=https://TU-FRONTEND.vercel.app`.
8. Redeploy backend en Railway.

## Verificacion Local

Backend:

```bash
cd backend
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
```

Imagen backend:

```bash
docker build -t vitalis360-backend ./backend
docker run --rm -p 8000:8000 -e VITALIS_DB_PATH=/tmp/vitalis.db vitalis360-backend
```

Frontend:

```bash
cd frontend
npm test
npm run build
```

Docker local:

```bash
cd "/ruta/al/repositorio"
docker compose up --build
```
