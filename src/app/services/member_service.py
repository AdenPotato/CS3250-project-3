"""
business rules for adding and removing project members.

Authors: bessarabian
"""

from ..models import ROLE_OWNER
from ..repositories.member_repo import MemberRepository
from .errors import ForbiddenError, NotFoundError, ValidationError


class MemberService:
    """rules and operations for project membership."""

    @staticmethod
    def list_members(project_id: int):
        """return the memberships shown on the members page."""
        return MemberRepository.list_for_project(project_id)

    @staticmethod
    def add_member(actor, project_id: int, username: str):
        """add a registered user to a project when the actor owns it."""
        MemberService._require_owner(project_id, actor.id)
        user = MemberRepository.find_user_by_username(username.strip())
        if user is None:
            raise ValidationError("No user with that username")
        if MemberRepository.get_membership(project_id, user.id) is not None:
            raise ValidationError("That user is already a member")
        return MemberRepository.add(project_id, user.id)

    @staticmethod
    def remove_member(actor, project_id: int, user_id: int) -> None:
        """remove a member from a project when the actor owns it."""
        MemberService._require_owner(project_id, actor.id)
        membership = MemberRepository.get_membership(project_id, user_id)
        if membership is None:
            raise NotFoundError("Membership not found")
        if membership.role == ROLE_OWNER:
            raise ValidationError("The project owner cannot be removed")
        MemberRepository.remove(membership)

    @staticmethod
    def _require_owner(project_id: int, actor_id: int) -> None:
        """raise ForbiddenError unless the actor owns the project."""
        membership = MemberRepository.get_membership(project_id, actor_id)
        if membership is None or membership.role != ROLE_OWNER:
            raise ForbiddenError("Only the project owner can manage members")
