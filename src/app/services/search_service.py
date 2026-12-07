"""
business rules for searching a project's issues by assignee, type, priority and status (US9).

Authors: Aden Lytle
"""

from dataclasses import dataclass
from typing import Optional

from ..models import ISSUE_STATUSES, ISSUE_TYPES, PRIORITIES
from ..repositories.issue_repo import IssueRepository
from ..repositories.project_repo import ProjectRepository
from ..repositories.search_repo import SearchRepository
from .errors import ForbiddenError, NotFoundError, ValidationError


@dataclass
class SearchFilters:
    """the fields a member filters on; a field left as none matches every issue.

    unassigned asks for the issues with no assignee, so it cannot go with assignee_id.
    """

    assignee_id: Optional[int] = None
    unassigned: bool = False
    issue_type: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None


class SearchService:
    """issue search for one project, allowed only to the project's members."""

    def __init__(self, project_id: int, user_id: int):
        self.project_id = project_id
        self.user_id = user_id

    def _require_member(self) -> None:
        """only members may search a project's issues; the owner is a member too."""
        if not self._is_member(self.user_id):
            raise ForbiddenError("only project members can search issues")

    def _is_member(self, user_id: int) -> bool:
        """return true if the user belongs to this project."""
        return ProjectRepository.get_membership(self.project_id, user_id) is not None

    @staticmethod
    def _field_columns(filters: SearchFilters) -> dict:
        """check the chosen type, priority and status and return them by column."""
        columns = {}
        choices = (
            ("issue_type", filters.issue_type, ISSUE_TYPES),
            ("priority", filters.priority, PRIORITIES),
            ("status", filters.status, ISSUE_STATUSES),
        )
        for column, value, allowed in choices:
            if value is None:
                continue
            if value not in allowed:
                raise ValidationError(f"{value!r} is not a valid {column.replace('_', ' ')}")
            columns[column] = value
        return columns

    def _assignee_columns(self, filters: SearchFilters) -> dict:
        """check the chosen assignee and return it as a column, none meaning unassigned."""
        if filters.unassigned and filters.assignee_id is not None:
            raise ValidationError("choose an assignee or unassigned, not both")
        if filters.unassigned:
            return {"assignee_id": None}
        if filters.assignee_id is None:
            return {}
        if not self._is_member(filters.assignee_id):
            raise ValidationError("assignee must be a member of the project")
        return {"assignee_id": filters.assignee_id}

    def project(self):
        """return the project being searched."""
        self._require_member()
        project = ProjectRepository.get_by_id(self.project_id)
        if project is None:
            raise NotFoundError("project not found")
        return project

    def list_assignees(self):
        """return the project's members, the only users an issue can be assigned to."""
        self._require_member()
        return IssueRepository.list_assignable_users(self.project_id)

    def search(self, filters: SearchFilters):
        """return the issues matching every chosen filter, from the backlog and every sprint.

        one filter narrows the list (US9.1); combined filters must all match (US9.2).
        """
        self._require_member()
        columns = {**self._field_columns(filters), **self._assignee_columns(filters)}
        return SearchRepository.find_issues(self.project_id, columns)
