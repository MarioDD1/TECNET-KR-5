# Task 2. Dockerized Tasks API

## Run locally

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run tests

```bash
pytest
```

## Run in Docker

```bash
docker compose up --build
curl http://localhost:8000/tasks -H "X-User-Id: 10"
curl http://localhost:8000/health
```

