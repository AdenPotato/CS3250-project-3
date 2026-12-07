"""
data access queries for the my work page: issues assigned to one user (US10).

Authors: Aden Lytle
"""

from ..models import Issue, Project, ProjectMember


class MyWorkRepository:
    """queries for the issues assigned to a user across all of their projects."""

    @staticmethod
    def list_assigned(user_id: int, exclude_status: str):
        """return the user's assigned issues in projects they belong to, minus one status.

        ordered by project key, then issue number, so each project's issues sit together.
        """
        return (
            Issue.query.join(Project, Project.id == Issue.project_id)
            .join(
                ProjectMember,
                (ProjectMember.project_id == Issue.project_id)
                & (ProjectMember.user_id == user_id),
            )
            .filter(Issue.assignee_id == user_id, Issue.status != exclude_status)
            .order_by(Project.key.asc(), Issue.issue_number.asc())
            .all()
        )
