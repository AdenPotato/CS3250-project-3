"""
data access queries for project records and memberships.

Authors: Isabella Eaton
"""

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
        return Project.query.get(project_id)
