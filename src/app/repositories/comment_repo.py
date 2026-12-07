"""Read and write issue comments.

Authors: Elijah Damian-Ortiz
"""

from sqlalchemy.orm import joinedload

from ..extensions import db
from ..models import Comment


class CommentRepository:
    """Store comments and retrieve an issue's discussion in display order."""

    @staticmethod
    def list_for_issue(issue_id):
        return (
            Comment.query.filter_by(issue_id=issue_id)
            .options(joinedload(Comment.author))
            .order_by(Comment.created_at.desc(), Comment.id.desc())
            .all()
        )

    @staticmethod
    def add(issue_id, author_id, body):
        db.session.add(Comment(issue_id=issue_id, author_id=author_id, body=body))
        db.session.commit()
