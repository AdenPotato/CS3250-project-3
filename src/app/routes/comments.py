"""Show and post comments on an issue.

Authors: Elijah Damian-Ortiz
"""

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user
from flask_wtf import FlaskForm
from wtforms import TextAreaField
from wtforms.validators import DataRequired

from ..authz import require_member
from ..services.comment_service import CommentService

comments_bp = Blueprint("comments", __name__, url_prefix="/projects/<int:project_id>")


class CommentForm(FlaskForm):
    """Accept a non-empty discussion entry."""

    body = TextAreaField("Comment", validators=[DataRequired(message="Enter a comment")])


@comments_bp.route("/issues/<int:issue_id>/comments", methods=["GET", "POST"])
@require_member
def index(project_id, issue_id):
    """Render the discussion or post a comment as the signed-in member."""
    service = CommentService(project_id, issue_id)
    form = CommentForm()
    if form.validate_on_submit():
        service.post(current_user.id, form.body.data)
        return redirect(url_for(".index", project_id=project_id, issue_id=issue_id))
    return render_template(
        "comments/index.html", title="Comments", issue=service.issue,
        project=service.issue.project, comments=service.comments(), form=form,
    ), 400 if form.is_submitted() else 200
