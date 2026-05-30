from app.schemas import TaskRead

tasks: dict[int, TaskRead] = {}
next_task_id = 1


def create_task(task: TaskRead) -> TaskRead:
    tasks[task.id] = task
    return task


def allocate_task_id() -> int:
    global next_task_id
    task_id = next_task_id
    next_task_id += 1
    return task_id


def clear_storage() -> None:
    global next_task_id
    tasks.clear()
    next_task_id = 1

