from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_current_user_id
from app.schemas import TaskCreate, TaskRead, TaskStatus, TaskStatusUpdate
from app.storage import allocate_task_id, create_task, tasks

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task_endpoint(payload: TaskCreate, user_id: int = Depends(get_current_user_id)) -> TaskRead:
    task = TaskRead(id=allocate_task_id(), owner_id=user_id, **payload.model_dump())
    return create_task(task)


@router.get("", response_model=list[TaskRead])
def list_tasks(
    status: TaskStatus | None = None,
    min_priority: int | None = None,
    user_id: int = Depends(get_current_user_id),
) -> list[TaskRead]:
    result = [task for task in tasks.values() if task.owner_id == user_id]
    if status is not None:
        result = [task for task in result if task.status == status]
    if min_priority is not None:
        result = [task for task in result if task.priority >= min_priority]
    return result


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int, user_id: int = Depends(get_current_user_id)) -> TaskRead:
    task = tasks.get(task_id)
    if task is None or task.owner_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskRead)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    user_id: int = Depends(get_current_user_id),
) -> TaskRead:
    task = get_task(task_id, user_id)
    updated = task.model_copy(update={"status": payload.status})
    tasks[task_id] = updated
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, user_id: int = Depends(get_current_user_id)) -> Response:
    task = tasks.get(task_id)
    if task is None or task.owner_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    del tasks[task_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)

