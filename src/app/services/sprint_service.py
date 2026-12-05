"""
business rules for planning sprints: create, fill, start and complete (US7).

Authors: Juan De La Garza
"""

from datetime import date

from sqlalchemy.exc import IntegrityError

from ..models import ROLE_OWNER, Sprint
from ..repositories import IssueRepository, ProjectRepository, SprintRepository
from .errors import ForbiddenError, NotFoundError, ValidationError

PLANNED = "Planned"
ACTIVE = "Active"
COMPLETED = "Completed"
DONE = "Done"
ALREADY_ACTIVE = "another sprint is already active"


def total_points(sprint: Sprint) -> int:
    """return the sum of story points of a sprint's issues; unestimated issues count 0."""
    return sum(issue.story_points or 0 for issue in sprint.issues)


class SprintService:
    """sprint planning rules for one project, enforced for a given acting user."""

    def __init__(self, project_id: int, user_id: int):
        self.project_id = project_id
        self.user_id = user_id

    def _require_owner(self) -> None:
        """only the project owner may plan sprints (US7.5)."""
        membership = ProjectRepository.get_membership(self.project_id, self.user_id)
        if membership is None or membership.role != ROLE_OWNER:
            raise ForbiddenError("only the project owner can plan sprints")

    def _get_sprint(self, sprint_id: int) -> Sprint:
        """return the project's sprint or raise NotFoundError."""
        sprint = SprintRepository.get_in_project(self.project_id, sprint_id)
        if sprint is None:
            raise NotFoundError("sprint not found")
        return sprint

    def list_sprints(self):
        """return the project's sprints, oldest first."""
        self._require_owner()
        return SprintRepository.list_by_project(self.project_id)

    def list_unplanned_issues(self):
        """return the project's issues that are in no sprint."""
        self._require_owner()
        return IssueRepository.list_without_sprint(self.project_id)

    def create_sprint(self, name: str, start_date: date, end_date: date) -> Sprint:
        """create a planned sprint whose end date is after its start date (US7.1)."""
        self._require_owner()
        name = (name or "").strip()
        if not name:
            raise ValidationError("sprint name is required")
        if start_date is None or end_date is None:
            raise ValidationError("start date and end date are required")
        if end_date <= start_date:
            raise ValidationError("end date must be after start date")
        sprint = SprintRepository.add(
            Sprint(
                project_id=self.project_id,
                name=name,
                start_date=start_date,
                end_date=end_date,
                status=PLANNED,
            )
        )
        SprintRepository.commit()
        return sprint

    def add_issues(self, sprint_id: int, issue_ids) -> Sprint:
        """move issues that are in no sprint into a planned sprint (US7.2)."""
        self._require_owner()
        sprint = self._get_sprint(sprint_id)
        if sprint.status != PLANNED:
            raise ValidationError("issues can only be added to a planned sprint")
        wanted = set(issue_ids or [])
        if not wanted:
            raise ValidationError("select at least one issue")
        issues = IssueRepository.list_by_ids(self.project_id, wanted)
        if len(issues) != len(wanted):
            raise ValidationError("an issue is not in this project")
        if any(issue.sprint_id is not None for issue in issues):
            raise ValidationError("an issue is already in a sprint")
        for issue in issues:
            issue.sprint_id = sprint.id
        SprintRepository.commit()
        return sprint

    def start_sprint(self, sprint_id: int) -> Sprint:
        """make a planned sprint active, refusing a second active sprint (US7.3)."""
        self._require_owner()
        sprint = self._get_sprint(sprint_id)
        if sprint.status != PLANNED:
            raise ValidationError("only a planned sprint can be started")
        if SprintRepository.get_active(self.project_id) is not None:
            raise ValidationError(ALREADY_ACTIVE)
        sprint.status = ACTIVE
        try:
            SprintRepository.commit()
        except IntegrityError as err:
            # another request started a sprint first; the partial unique index caught it
            SprintRepository.rollback()
            raise ValidationError(ALREADY_ACTIVE) from err
        return sprint

    def complete_sprint(self, sprint_id: int) -> Sprint:
        """complete an active sprint and return its unfinished issues to no sprint (US7.4)."""
        self._require_owner()
        sprint = self._get_sprint(sprint_id)
        if sprint.status != ACTIVE:
            raise ValidationError("only an active sprint can be completed")
        for issue in list(sprint.issues):
            if issue.status != DONE:
                issue.sprint_id = None
        sprint.status = COMPLETED
        SprintRepository.commit()
        return sprint
