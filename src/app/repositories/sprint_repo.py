"""
data access queries for sprint records.

Authors: Isabella Eaton, Juan De La Garza
"""

from ..extensions import db
from ..models import Sprint


class SprintRepository:
    """queries for sprint entities."""

    @staticmethod
    def list_by_project(project_id: int):
        """return all sprints for a project ordered by id."""
        return Sprint.query.filter_by(project_id=project_id).order_by(Sprint.id.asc()).all()

    @staticmethod
    def get_in_project(project_id: int, sprint_id: int):
        """return a sprint only if it belongs to the project, otherwise none."""
        return Sprint.query.filter_by(id=sprint_id, project_id=project_id).first()

    @staticmethod
    def get_active(project_id: int):
        """return the project's active sprint, if there is one."""
        return Sprint.query.filter_by(project_id=project_id, status="Active").first()

    @staticmethod
    def add(sprint: Sprint) -> Sprint:
        """stage a new sprint and flush so it gets an id."""
        db.session.add(sprint)
        db.session.flush()
        return sprint

    @staticmethod
    def commit() -> None:
        """commit the current unit of work."""
        db.session.commit()

    @staticmethod
    def rollback() -> None:
        """discard the current unit of work after a failed write."""
        db.session.rollback()
