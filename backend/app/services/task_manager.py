"""
爬取任务状态管理
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, Dict
import asyncio


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ScraperTask:
    task_id: str
    status: TaskStatus = TaskStatus.PENDING
    total: int = 0
    completed: int = 0
    failed: int = 0
    message: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None

    @property
    def progress(self) -> float:
        if self.total == 0:
            return 0
        return round((self.completed + self.failed) / self.total * 100, 1)

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "status": self.status.value,
            "total": self.total,
            "completed": self.completed,
            "failed": self.failed,
            "progress": self.progress,
            "message": self.message,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
        }


class TaskManager:
    """简单的任务管理器（内存存储）"""

    def __init__(self):
        self._tasks: Dict[str, ScraperTask] = {}
        self._current_task_id: Optional[str] = None
        self._lock = asyncio.Lock()

    async def create_task(self, task_id: str, total: int) -> ScraperTask:
        async with self._lock:
            task = ScraperTask(task_id=task_id, total=total)
            self._tasks[task_id] = task
            return task

    async def get_task(self, task_id: str) -> Optional[ScraperTask]:
        return self._tasks.get(task_id)

    async def get_current_task(self) -> Optional[ScraperTask]:
        if self._current_task_id:
            return self._tasks.get(self._current_task_id)
        return None

    async def set_current_task(self, task_id: str):
        self._current_task_id = task_id

    async def clear_current_task(self):
        self._current_task_id = None

    async def is_running(self) -> bool:
        if self._current_task_id:
            task = self._tasks.get(self._current_task_id)
            if task and task.status == TaskStatus.RUNNING:
                return True
        return False

    async def update_task(
        self,
        task_id: str,
        status: Optional[TaskStatus] = None,
        completed: Optional[int] = None,
        failed: Optional[int] = None,
        message: Optional[str] = None,
    ):
        async with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return

            if status:
                task.status = status
                if status == TaskStatus.RUNNING and not task.started_at:
                    task.started_at = datetime.now()
                elif status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
                    task.finished_at = datetime.now()

            if completed is not None:
                task.completed = completed
            if failed is not None:
                task.failed = failed
            if message is not None:
                task.message = message

    async def increment_completed(self, task_id: str):
        async with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.completed += 1

    async def increment_failed(self, task_id: str):
        async with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.failed += 1


# 全局任务管理器实例
task_manager = TaskManager()
