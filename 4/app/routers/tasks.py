from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskRead, TaskStatus, TaskStatusUpdate, User
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> TaskRead:
    return storage.create(payload.model_dump(), owner_id=user.id)


@router.get("", response_model=list[TaskRead])
def list_tasks(
    status: TaskStatus | None = None,
    min_priority: int | None = None,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> list[TaskRead]:
    result = storage.list_for_user(user.id)
    if status is not None:
        result = [task for task in result if task.status == status]
    if min_priority is not None:
        result = [task for task in result if task.priority >= min_priority]
    return result


@router.get("/{task_id}", response_model=TaskRead)
def get_task(
    task_id: int,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> TaskRead:
    task = storage.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskRead)
def update_status(
    task_id: int,
    payload: TaskStatusUpdate,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> TaskRead:
    task = get_task(task_id, user, storage)
    updated = task.model_copy(update={"status": payload.status})
    storage.tasks[task_id] = updated
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> Response:
    task = storage.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    storage.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

