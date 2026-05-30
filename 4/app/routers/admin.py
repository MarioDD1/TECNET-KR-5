from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_storage, require_admin
from app.schemas import User
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def stats(
    _: User = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage),
) -> dict[str, object]:
    return storage.stats()


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_any_task(
    task_id: int,
    _: User = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage),
) -> Response:
    if storage.get(task_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    storage.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
