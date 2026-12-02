"""
data access queries for sprint records.

Authors: Isabella Eaton
"""

from ..models import Sprint


class SprintRepository:
    """queries for sprint entities."""

    @staticmethod
    def list_by_project(project_id: int):
        """return all sprints for a project ordered by id."""
        return Sprint.query.filter_by(project_id=project_id).order_by(Sprint.id.asc()).all()
