"""
data access queries for issue records.

Authors: Isabella Eaton, Juan De La Garza
"""

from ..models import Issue


class IssueRepository:
    """queries for issue entities."""

    @staticmethod
    def list_by_project(project_id: int):
        """return all issues for a project ordered by issue number."""
        return (
            Issue.query.filter_by(project_id=project_id)
            .order_by(Issue.issue_number.asc())
            .all()
        )

    @staticmethod
    def list_without_sprint(project_id: int):
        """return the project's issues that are in no sprint, by issue number."""
        return (
            Issue.query.filter_by(project_id=project_id, sprint_id=None)
            .order_by(Issue.issue_number.asc())
            .all()
        )

    @staticmethod
    def list_by_ids(project_id: int, issue_ids):
        """return the issues with the given ids that belong to the project."""
        if not issue_ids:
            return []
        return (
            Issue.query.filter(Issue.project_id == project_id, Issue.id.in_(issue_ids))
            .order_by(Issue.issue_number.asc())
            .all()
        )
