"""Manage the discussion for an issue within its project.

Authors: Elijah Damian-Ortiz
"""

from ..repositories.comment_repo import CommentRepository
from ..repositories.issue_repo import IssueRepository
from .errors import NotFoundError, ValidationError


class CommentService:
    """Scope reads and writes to the issue selected in the current project."""

    def __init__(self, project_id, issue_id):
        self.issue = IssueRepository.get_in_project(project_id, issue_id)
        if self.issue is None:
            raise NotFoundError("Issue not found")

    def comments(self):
        return CommentRepository.list_for_issue(self.issue.id)

    def post(self, author_id, body):
        body = body.strip()
        if not body:
            raise ValidationError("Enter a comment")
        CommentRepository.add(self.issue.id, author_id, body)
