"""
data access queries and writes for project memberships.

Authors: bessarabian
"""

from ..extensions import db
from ..models import ROLE_MEMBER, ProjectMember, User


class MemberRepository:
    """queries and writes for project member records."""

    @staticmethod
    def list_for_project(project_id: int):
        """return memberships for a project ordered by username."""
        return (
            ProjectMember.query.join(User, ProjectMember.user_id == User.id)
            .filter(ProjectMember.project_id == project_id)
            .order_by(User.username.asc())
            .all()
        )

    @staticmethod
    def get_membership(project_id: int, user_id: int):
        """return one user's membership in a project, if it exists."""
        return ProjectMember.query.filter_by(
            project_id=project_id, user_id=user_id
        ).first()

    @staticmethod
    def find_user_by_username(username: str):
        """return a registered user by username, if it exists."""
        return User.query.filter_by(username=username).first()

    @staticmethod
    def add(project_id: int, user_id: int, role: str = ROLE_MEMBER):
        """create and commit a project membership."""
        membership = ProjectMember(project_id=project_id, user_id=user_id, role=role)
        db.session.add(membership)
        db.session.commit()
        return membership

    @staticmethod
    def remove(membership: ProjectMember) -> None:
        """delete and commit a project membership."""
        db.session.delete(membership)
        db.session.commit()
