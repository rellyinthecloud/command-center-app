"""Agent Task Lifecycle — Typed task states with pre/post hooks."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Task lifecycle states."""

    INBOX = "inbox"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    DONE = "done"
    FAILED = "failed"
    BLOCKED = "blocked"


class TaskPriority(str, Enum):
    """Task priority levels."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TaskRecord(BaseModel):
    """Individual task with full audit trail."""

    task_id: str
    agent_name: str
    description: str
    status: TaskStatus = TaskStatus.INBOX
    priority: TaskPriority = TaskPriority.MEDIUM
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    artifacts: list[str] = []  # file paths
    findings: list[str] = []
    blockers: list[str] = []
    metadata: dict = {}

    def pre_turn(self) -> bool:
        """Pre-turn hook: validate task alignment.
        
        Returns True if task is aligned and ready to execute.
        """
        if self.status in (TaskStatus.DONE, TaskStatus.FAILED):
            return False
        self.started_at = self.started_at or datetime.utcnow()
        self.status = TaskStatus.IN_PROGRESS
        return True

    def post_turn(self, success: bool, findings: list[str] = None, artifacts: list[str] = None) -> None:
        """Post-turn hook: update state, log findings, queue next.
        
        Args:
            success: Whether the turn completed successfully
            findings: List of findings to append
            artifacts: List of artifact paths to append
        """
        if findings:
            self.findings.extend(findings)
        if artifacts:
            self.artifacts.extend(artifacts)
        if success:
            self.status = TaskStatus.REVIEW
            self.completed_at = datetime.utcnow()
        else:
            self.status = TaskStatus.FAILED


class TaskList(BaseModel):
    """Active task registry for an agent."""

    agent_name: str
    tasks: list[TaskRecord] = []
    max_active: int = 5
    efficiency_threshold: float = 0.7  # 70% tasks must succeed

    def add_task(self, description: str, priority: TaskPriority = TaskPriority.MEDIUM, metadata: dict = None) -> TaskRecord:
        """Add a new task to the queue."""
        task = TaskRecord(
            task_id=f"{self.agent_name}_{datetime.utcnow().isoformat()}",
            agent_name=self.agent_name,
            description=description,
            priority=priority,
            metadata=metadata or {},
        )
        self.tasks.append(task)
        return task

    def get_active(self) -> list[TaskRecord]:
        """Get currently active tasks."""
        return [t for t in self.tasks if t.status in (TaskStatus.IN_PROGRESS, TaskStatus.ASSIGNED)]

    def get_pending(self) -> list[TaskRecord]:
        """Get inbox/assigned tasks."""
        return [t for t in self.tasks if t.status in (TaskStatus.INBOX, TaskStatus.ASSIGNED)]

    def get_failed(self) -> list[TaskRecord]:
        """Get failed tasks for retry analysis."""
        return [t for t in self.tasks if t.status == TaskStatus.FAILED]

    def efficiency(self) -> float:
        """Calculate task success ratio."""
        completed = [t for t in self.tasks if t.status in (TaskStatus.DONE, TaskStatus.FAILED)]
        if not completed:
            return 1.0
        return len([t for t in completed if t.status == TaskStatus.DONE]) / len(completed)

    def check_health(self) -> tuple[bool, Optional[str]]:
        """Check if agent is meeting efficiency threshold.
        
        Returns (healthy, reason) tuple.
        """
        eff = self.efficiency()
        if eff < self.efficiency_threshold:
            return False, f"Efficiency {eff:.2%} below threshold {self.efficiency_threshold:.0%}"
        return True, None
