"""
project member routes for listing, adding and removing members.

Authors: bessarabian
"""

from flask import Blueprint, abort, redirect, render_template, url_for
from flask_login import current_user

from ..authz import require_owner
from ..forms import AddMemberForm
from ..repositories import ProjectRepository
from ..services.errors import NotFoundError, ValidationError
from ..services.member_service import MemberService

members_bp = Blueprint(
    "members", __name__, url_prefix="/projects/<int:project_id>/members"
)


def _get_project_or_404(project_id: int):
    """return the project or abort with 404 when it does not exist."""
    project = ProjectRepository.get_by_id(project_id)
    if project is None:
        abort(404)
    return project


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
    project = _get_project_or_404(project_id)
    return _render_page(project, AddMemberForm())


@members_bp.post("")
@require_owner
def add(project_id: int):
    """add a registered user to the project by username."""
    project = _get_project_or_404(project_id)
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
    """remove a member from the project."""
    project = _get_project_or_404(project_id)
    try:
        MemberService.remove_member(current_user, project.id, user_id)
    except (ValidationError, NotFoundError) as err:
        return _render_page(project, AddMemberForm(), error=str(err))
    return redirect(url_for("members.index", project_id=project.id))
