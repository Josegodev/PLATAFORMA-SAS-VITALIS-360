# Vitalis 360 MVP

MVP local basado en la arquitectura `arquitectura_plataforma.puml`.

## Ejecutar

```bash
docker compose up --build
```

URLs:

- Frontend: http://localhost:5173
- Backend docs: http://localhost:8000/docs
- Health: http://localhost:8000/healthz

## Flujos Demo

- Juan empleado: responde encuesta, usa chat EAP Vital y solicita derivacion EAP.
- Carmen RRHH: revisa dashboard agregado y consola de auditoria.

## Tests

Backend:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
```

Frontend:

```bash
cd frontend
npm install
npm test
```

## Alcance MVP

- Chatbot determinista por reglas, sin LLM.
- RRHH solo ve datos agregados.
- Auditoria append-only para eventos tecnicos y de negocio.
- SQLite persistido mediante volumen Docker `vitalis_data`.
