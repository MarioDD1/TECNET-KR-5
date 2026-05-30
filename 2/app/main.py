import os

from fastapi import FastAPI

from app.routers.tasks import router as tasks_router

app = FastAPI(title="Task 2 API")
app.include_router(tasks_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}

