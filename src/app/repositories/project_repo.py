"""
data access queries for project records and memberships.

Authors: Isabella Eaton, Juan De La Garza
"""

from ..extensions import db
from ..models import Project, ProjectMember


class ProjectRepository:
    """queries for project entities."""

    @staticmethod
    def list_for_user(user_id: int):
        """return projects where the given user is a member or owner."""
        return (
            Project.query.join(ProjectMember, Project.id == ProjectMember.project_id)
            .filter(ProjectMember.user_id == user_id)
            .order_by(Project.name.asc())
            .all()
        )

    @staticmethod
    def get_by_id(project_id: int):
        """return a single project by primary key or none."""
        return db.session.get(Project, project_id)

    @staticmethod
    def get_for_update(project_id: int):
        """return a project with its row locked until the transaction ends.

        use it before allocate_issue_number so two creates cannot take the same number.
        """
        return db.session.get(Project, project_id, with_for_update=True)

    @staticmethod
    def get_membership(project_id: int, user_id: int):
        """return the user's membership row in the project, or none."""
        return ProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first()
