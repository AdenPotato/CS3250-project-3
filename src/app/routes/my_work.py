"""
my work page route: every unfinished issue assigned to the signed-in user (US10).

Authors: Aden Lytle
"""

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from ..services.my_work_service import NOTHING_ASSIGNED, MyWorkService

my_work_bp = Blueprint("my_work", __name__)


@my_work_bp.get("/my-work")
@login_required
def index():
    """list the user's open assigned issues, or the empty message (US10.1-US10.3)."""
    issues = MyWorkService(current_user.id).open_issues()
    return render_template(
        "my_work/index.html",
        title="My Work",
        issues=issues,
        nothing_assigned=NOTHING_ASSIGNED,
    )
