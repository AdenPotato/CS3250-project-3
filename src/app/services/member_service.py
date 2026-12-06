"""
business rules for adding and removing project members (US4).

Authors: bessarabian, Aden Lytle
"""

from ..models import ROLE_OWNER
from ..repositories.member_repo import MemberRepository
from ..repositories.project_repo import ProjectRepository
from .errors import ForbiddenError, NotFoundError, ValidationError


class MemberService:
    """rules and operations for project membership."""

    @staticmethod
    def get_project(project_id: int):
        """return the project, or raise NotFoundError when it does not exist."""
        project = ProjectRepository.get_by_id(project_id)
        if project is None:
            raise NotFoundError("Project not found")
        return project

    @staticmethod
    def list_members(project_id: int):
        """return the memberships shown on the members page."""
        return MemberRepository.list_for_project(project_id)

    @staticmethod
    def add_member(actor, project_id: int, username: str):
        """add a registered user to a project when the actor owns it (US4.1, US4.2)."""
        MemberService._require_owner(project_id, actor.id)
        username = username.strip()
        user = MemberRepository.find_user_by_username(username)
        if user is None:
            raise ValidationError(f'No registered user named "{username}"')
        if MemberRepository.get_membership(project_id, user.id) is not None:
            raise ValidationError(f'"{username}" is already a member of this project')
        return MemberRepository.add(project_id, user.id)

    @staticmethod
    def remove_member(actor, project_id: int, user_id: int) -> None:
        """remove a member from a project when the actor owns it (US4.3)."""
        MemberService._require_owner(project_id, actor.id)
        membership = MemberRepository.get_membership(project_id, user_id)
        if membership is None:
            raise NotFoundError("That user is not a member of this project")
        if membership.role == ROLE_OWNER:
            raise ValidationError("The project owner cannot be removed")
        MemberRepository.remove(membership)

    @staticmethod
    def _require_owner(project_id: int, actor_id: int) -> None:
        """raise ForbiddenError unless the actor owns the project (US4.4)."""
        membership = MemberRepository.get_membership(project_id, actor_id)
        if membership is None or membership.role != ROLE_OWNER:
            raise ForbiddenError("Only the project owner can manage members")
