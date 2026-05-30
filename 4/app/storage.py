from collections import Counter

from app.schemas import TaskRead


class TaskStorage:
    def __init__(self) -> None:
        self.tasks: dict[int, TaskRead] = {}
        self.next_task_id = 1

    def create(self, payload: dict[str, object], owner_id: int) -> TaskRead:
        task = TaskRead(id=self.next_task_id, owner_id=owner_id, **payload)
        self.tasks[task.id] = task
        self.next_task_id += 1
        return task

    def get(self, task_id: int) -> TaskRead | None:
        return self.tasks.get(task_id)

    def list_for_user(self, owner_id: int) -> list[TaskRead]:
        return [task for task in self.tasks.values() if task.owner_id == owner_id]

    def delete(self, task_id: int) -> None:
        self.tasks.pop(task_id, None)

    def stats(self) -> dict[str, object]:
        counts = Counter(task.status for task in self.tasks.values())
        return {
            "total_tasks": len(self.tasks),
            "by_status": {
                "todo": counts["todo"],
                "in_progress": counts["in_progress"],
                "done": counts["done"],
            },
        }

    def clear(self) -> None:
        self.tasks.clear()
        self.next_task_id = 1


storage = TaskStorage()

