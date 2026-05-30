from fastapi import FastAPI

from app.routers.tasks import router as tasks_router

app = FastAPI(title="Task 1 API")
app.include_router(tasks_router)

