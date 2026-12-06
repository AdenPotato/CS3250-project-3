"""
project member routes for listing, adding and removing members (US4).

Authors: bessarabian, Aden Lytle
"""

from flask import Blueprint, abort, redirect, render_template, url_for
from flask_login import current_user

from ..authz import require_owner
from ..forms import AddMemberForm, RemoveMemberForm
from ..services.errors import ValidationError
from ..services.member_service import MemberService

members_bp = Blueprint(
    "members", __name__, url_prefix="/projects/<int:project_id>/members"
)


def _render_page(project, form, error=None):
    """render the members page with its current member list."""
    return render_template(
        "members/index.html",
        title="Members",
        project=project,
        members=MemberService.list_members(project.id),
        form=form,
        error=error,
    )


@members_bp.get("")
@require_owner
def index(project_id: int):
    """show the project's members and the add-member form."""
    project = MemberService.get_project(project_id)
    return _render_page(project, AddMemberForm())


@members_bp.post("")
@require_owner
def add(project_id: int):
    """add a registered user to the project by username."""
    project = MemberService.get_project(project_id)
    form = AddMemberForm()
    if not form.validate_on_submit():
        return _render_page(project, form)
    try:
        MemberService.add_member(current_user, project.id, form.username.data)
    except ValidationError as err:
        return _render_page(project, form, error=str(err))
    return redirect(url_for("members.index", project_id=project.id))


@members_bp.post("/<int:user_id>/remove")
@require_owner
def remove(project_id: int, user_id: int):
    """remove a member from the project; an unknown member falls through to a 404."""
    project = MemberService.get_project(project_id)
    if not RemoveMemberForm().validate_on_submit():
        abort(400)
    try:
        MemberService.remove_member(current_user, project.id, user_id)
    except ValidationError as err:
        return _render_page(project, AddMemberForm(), error=str(err))
    return redirect(url_for("members.index", project_id=project.id))
