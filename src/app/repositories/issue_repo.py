"""
data access queries for issue records.

Authors: Isabella Eaton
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
