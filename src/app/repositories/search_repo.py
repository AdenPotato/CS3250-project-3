"""
data access query for searching a project's issues by field (US9).

Authors: Aden Lytle
"""

from sqlalchemy.orm import joinedload

from ..models import Issue


class SearchRepository:
    """queries that filter a project's issues across the backlog and every sprint."""

    @staticmethod
    def find_issues(project_id: int, filters: dict):
        """return the project's issues whose columns equal every given value, by number.

        filters maps an issue column name to the value it must hold; a value of none
        matches a null column, so {"assignee_id": None} finds the unassigned issues.
        """
        return (
            Issue.query.filter_by(project_id=project_id, **filters)
            .options(joinedload(Issue.assignee), joinedload(Issue.sprint))
            .order_by(Issue.issue_number.asc())
            .all()
        )
