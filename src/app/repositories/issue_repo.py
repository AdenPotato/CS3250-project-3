"""
data access queries for issue records.

Authors: Isabella Eaton, Juan De La Garza, Aden Lytle
"""

from ..extensions import db
from ..models import Issue, ProjectMember, User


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

    @staticmethod
    def list_for_board(project_id: int, sprint_id=None):
        """return the issues the board shows: one sprint's issues, or all when sprint_id is none."""
        query = Issue.query.filter_by(project_id=project_id)
        if sprint_id is not None:
            query = query.filter_by(sprint_id=sprint_id)
        return query.order_by(Issue.issue_number.asc()).all()

    @staticmethod
    def get_in_project(project_id: int, issue_id: int):
        """return an issue only if it belongs to the project, otherwise none."""
        return Issue.query.filter_by(id=issue_id, project_id=project_id).first()

    @staticmethod
    def list_assignable_users(project_id: int):
        """return the users who are members of the project, by username (US5.5)."""
        return (
            User.query.join(ProjectMember, ProjectMember.user_id == User.id)
            .filter(ProjectMember.project_id == project_id)
            .order_by(User.username.asc())
            .all()
        )

    @staticmethod
    def add(issue: Issue) -> Issue:
        """stage a new issue and flush so it gets an id."""
        db.session.add(issue)
        db.session.flush()
        return issue

    @staticmethod
    def delete(issue: Issue) -> None:
        """stage the removal of an issue; its comments go with it."""
        db.session.delete(issue)

    @staticmethod
    def commit() -> None:
        """commit the current unit of work."""
        db.session.commit()

    @staticmethod
    def rollback() -> None:
        """discard the current unit of work after a failed write."""
        db.session.rollback()
