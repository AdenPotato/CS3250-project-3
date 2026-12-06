"""
data access queries for project records and memberships.

Authors: Isabella Eaton, Juan De La Garza, Aden Lytle
"""

from ..extensions import db
from ..models import ROLE_OWNER, Project, ProjectMember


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

    @staticmethod
    def key_exists(key: str) -> bool:
        """return true if any project already uses the given key."""
        return Project.query.filter_by(key=key).first() is not None

    @staticmethod
    def add_with_owner(name: str, key: str, owner_id: int) -> Project:
        """stage a new project and its owner membership in the current transaction."""
        project = Project(name=name, key=key)
        db.session.add(project)
        db.session.flush()
        db.session.add(ProjectMember(project_id=project.id, user_id=owner_id, role=ROLE_OWNER))
        return project

    @staticmethod
    def commit() -> None:
        """commit the current unit of work."""
        db.session.commit()

    @staticmethod
    def rollback() -> None:
        """discard the current unit of work."""
        db.session.rollback()
