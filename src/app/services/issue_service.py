"""
business rules for the backlog: create, edit and delete issues (US5).

Authors: Aden Lytle
"""

from dataclasses import dataclass
from typing import Optional

from sqlalchemy.exc import IntegrityError

from ..models import ISSUE_TYPES, PRIORITIES, STORY_POINTS, Issue
from ..repositories import IssueRepository, ProjectRepository
from .errors import ForbiddenError, NotFoundError, ValidationError

TODO = "To Do"
TITLE_REQUIRED = "title is required"
TITLE_MAX_LENGTH = 200
POINTS_ALLOWED = "story points must be one of 1, 2, 3, 5, 8, 13"
ASSIGNEE_NOT_MEMBER = "assignee must be a member of the project"


class IssueFieldError(ValidationError):
    """a validation error that names the form field it belongs to."""

    def __init__(self, field: str, message: str):
        super().__init__(message)
        self.field = field


@dataclass
class IssueDraft:
    """the values a member enters for an issue, before the rules are checked."""

    title: str
    issue_type: str
    priority: str
    description: str = ""
    story_points: Optional[int] = None
    assignee_id: Optional[int] = None


class IssueService:
    """backlog rules for one project, enforced for a given acting user."""

    def __init__(self, project_id: int, user_id: int):
        self.project_id = project_id
        self.user_id = user_id

    def _require_member(self) -> None:
        """any project member may manage issues; the owner is a member too."""
        if ProjectRepository.get_membership(self.project_id, self.user_id) is None:
            raise ForbiddenError("only project members can manage issues")

    def _get_issue(self, issue_id: int) -> Issue:
        """return the project's issue or raise NotFoundError."""
        issue = IssueRepository.get_in_project(self.project_id, issue_id)
        if issue is None:
            raise NotFoundError("issue not found")
        return issue

    def _clean(self, draft: IssueDraft) -> IssueDraft:
        """check a draft against the US5 rules and return it with a trimmed title."""
        title = (draft.title or "").strip()
        if not title:
            raise IssueFieldError("title", TITLE_REQUIRED)
        if len(title) > TITLE_MAX_LENGTH:
            raise IssueFieldError("title", f"title must be at most {TITLE_MAX_LENGTH} characters")
        if draft.issue_type not in ISSUE_TYPES:
            raise IssueFieldError("issue_type", "type must be story, bug or task")
        if draft.priority not in PRIORITIES:
            raise IssueFieldError("priority", "priority must be low, medium or high")
        if draft.story_points is not None and draft.story_points not in STORY_POINTS:
            raise IssueFieldError("story_points", POINTS_ALLOWED)
        if draft.assignee_id is not None and not self._is_member(draft.assignee_id):
            raise IssueFieldError("assignee_id", ASSIGNEE_NOT_MEMBER)
        return IssueDraft(
            title=title,
            issue_type=draft.issue_type,
            priority=draft.priority,
            description=(draft.description or "").strip(),
            story_points=draft.story_points,
            assignee_id=draft.assignee_id,
        )

    def _is_member(self, user_id: int) -> bool:
        """return true if the user belongs to this project."""
        return ProjectRepository.get_membership(self.project_id, user_id) is not None

    def project(self):
        """return the project the backlog belongs to."""
        self._require_member()
        project = ProjectRepository.get_by_id(self.project_id)
        if project is None:
            raise NotFoundError("project not found")
        return project

    def list_backlog(self):
        """return the project's issues that are in no sprint (US5.6)."""
        self._require_member()
        return IssueRepository.list_without_sprint(self.project_id)

    def list_assignees(self):
        """return the users an issue may be assigned to: project members only (US5.5)."""
        self._require_member()
        return IssueRepository.list_assignable_users(self.project_id)

    def get_issue(self, issue_id: int) -> Issue:
        """return one of the project's issues, or raise NotFoundError."""
        self._require_member()
        return self._get_issue(issue_id)

    def create_issue(self, draft: IssueDraft) -> Issue:
        """create a To Do issue keyed with the project key and the next number (US5.1)."""
        self._require_member()
        clean = self._clean(draft)
        project = ProjectRepository.get_for_update(self.project_id)
        issue = Issue(
            project_id=self.project_id,
            issue_number=project.allocate_issue_number(),
            status=TODO,
            sprint_id=None,
            **vars(clean),
        )
        IssueRepository.add(issue)
        try:
            IssueRepository.commit()
        except IntegrityError as err:
            # the (project, number) unique constraint is the backstop for a duplicate key
            IssueRepository.rollback()
            raise ValidationError("the issue could not be saved, please try again") from err
        return issue

    def update_issue(self, issue_id: int, draft: IssueDraft) -> Issue:
        """change an issue's title, description, type, priority, points or assignee (US5.3)."""
        self._require_member()
        issue = self._get_issue(issue_id)
        for name, value in vars(self._clean(draft)).items():
            setattr(issue, name, value)
        IssueRepository.commit()
        return issue

    def delete_issue(self, issue_id: int) -> str:
        """delete an issue from the project and return its key (US5.4)."""
        self._require_member()
        issue = self._get_issue(issue_id)
        key = issue.issue_key
        IssueRepository.delete(issue)
        IssueRepository.commit()
        return key
