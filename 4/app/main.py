from fastapi import FastAPI

from app.routers import admin, tasks, users

app = FastAPI(title="Task 4 Modular API")
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)

