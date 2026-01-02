"""Task data model for todo application.

This module defines the Task dataclass representing a single todo task.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Task:
    """
    Represents a single todo task.

    Attributes:
        id: Unique task identifier (auto-generated, sequential)
        title: Task title (1-100 characters)
        description: Task description (max 500 characters)
        status: Completion status ("incomplete" or "complete")
        created_at: UTC timestamp when task was created
    """

    id: int
    title: str
    description: str
    status: str
    created_at: datetime

    def to_dict(self) -> dict:
        """
        Convert task to dictionary for JSON serialization.

        Returns:
            Dictionary representation of the task with ISO 8601 timestamp.
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() + 'Z'
        }
