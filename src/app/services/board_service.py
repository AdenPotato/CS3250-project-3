"""
business rules for the board: which issues show, grouped by status, and status changes (US6).

Authors: Juan De La Garza
"""

from ..models import ISSUE_STATUSES
from ..repositories import IssueRepository, ProjectRepository, SprintRepository
from .errors import ForbiddenError, NotFoundError, ValidationError

NO_ISSUES = "No issues to show"


class BoardService:
    """board rules for one project, enforced for a given acting user."""

    def __init__(self, project_id: int, user_id: int):
        self.project_id = project_id
        self.user_id = user_id

    def _require_member(self) -> None:
        """any project member may view and use the board; the owner is a member too."""
        if ProjectRepository.get_membership(self.project_id, self.user_id) is None:
            raise ForbiddenError("only project members can use the board")

    def board(self) -> dict:
        """return the heading and issues grouped by status (US6.1, US6.2).

        when a sprint is active only its issues show and its name is the heading.
        """
        self._require_member()
        active = SprintRepository.get_active(self.project_id)
        issues = IssueRepository.list_for_board(
            self.project_id, sprint_id=active.id if active else None
        )
        columns = {status: [] for status in ISSUE_STATUSES}
        for issue in issues:
            columns[issue.status].append(issue)
        return {
            "heading": active.name if active else "Board",
            "active_sprint": active,
            "columns": columns,
            "is_empty": not issues,
        }

    def change_status(self, issue_id: int, status: str):
        """move an issue to another status column and save it (US6.3)."""
        self._require_member()
        if status not in ISSUE_STATUSES:
            raise ValidationError("status must be To Do, In Progress or Done")
        issue = IssueRepository.get_in_project(self.project_id, issue_id)
        if issue is None:
            raise NotFoundError("issue not found")
        issue.status = status
        SprintRepository.commit()
        return issue
