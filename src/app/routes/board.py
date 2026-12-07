"""
board page routes: status columns and status changes (US6).

Authors: Juan De La Garza
"""

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user

from ..authz import require_member
from ..forms import StatusForm
from ..repositories import ProjectRepository
from ..services.board_service import NO_ISSUES, BoardService
from ..services.errors import ValidationError

board_bp = Blueprint("board", __name__, url_prefix="/projects/<int:project_id>/board")


@board_bp.get("")
@require_member
def index(project_id: int):
    """show the board's three status columns, or the empty message (US6.1, US6.2, US6.4)."""
    data = BoardService(project_id, current_user.id).board()
    return render_template(
        "board/index.html",
        title=data["heading"],
        project=ProjectRepository.get_by_id(project_id),
        board=data,
        status_form=StatusForm(),
        no_issues=NO_ISSUES,
    )


@board_bp.post("/issues/<int:issue_id>/status")
@require_member
def change_status(project_id: int, issue_id: int):
    """change an issue's status and return to the board (US6.3)."""
    form = StatusForm()
    if form.validate_on_submit():
        try:
            BoardService(project_id, current_user.id).change_status(issue_id, form.status.data)
        except ValidationError as err:
            flash(str(err), "error")
    else:
        flash("status must be To Do, In Progress or Done", "error")
    return redirect(url_for("board.index", project_id=project_id))
