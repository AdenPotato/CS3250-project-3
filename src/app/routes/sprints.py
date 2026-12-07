"""
sprints page routes: list, create, fill, start and complete sprints (US7).

Authors: Juan De La Garza
"""

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user

from ..authz import require_owner
from ..forms import AddIssuesForm, SprintActionForm, SprintForm
from ..repositories import ProjectRepository
from ..services.errors import ValidationError
from ..services.sprint_service import SprintService, total_points

sprints_bp = Blueprint("sprints", __name__, url_prefix="/projects/<int:project_id>/sprints")


def _service(project_id: int) -> SprintService:
    """return the sprint service acting as the signed-in user."""
    return SprintService(project_id, current_user.id)


def _issue_choices(issues):
    """turn issues into checkbox choices labelled with key, title and points."""
    choices = []
    for issue in issues:
        points = issue.story_points if issue.story_points is not None else "-"
        choices.append((issue.id, f"{issue.issue_key} {issue.title} ({points} pts)"))
    return choices


def _render_page(project_id: int, form: SprintForm, status: int = 200):
    """render the sprints page with the create form and every sprint."""
    service = _service(project_id)
    unplanned = service.list_unplanned_issues()
    add_form = AddIssuesForm()
    add_form.issue_ids.choices = _issue_choices(unplanned)
    page = render_template(
        "sprints/index.html",
        title="Sprints",
        project=ProjectRepository.get_by_id(project_id),
        sprints=service.list_sprints(),
        unplanned=unplanned,
        form=form,
        add_form=add_form,
        action_form=SprintActionForm(),
        total_points=total_points,
    )
    return page, status


@sprints_bp.get("")
@require_owner
def index(project_id: int):
    """show the project's sprints and the form to create one."""
    return _render_page(project_id, SprintForm())


@sprints_bp.post("")
@require_owner
def create(project_id: int):
    """create a planned sprint, or re-show the form with its errors (US7.1)."""
    form = SprintForm()
    if not form.validate_on_submit():
        return _render_page(project_id, form, status=400)
    try:
        sprint = _service(project_id).create_sprint(
            form.name.data, form.start_date.data, form.end_date.data
        )
    except ValidationError as err:
        form.end_date.errors.append(str(err))
        return _render_page(project_id, form, status=400)
    flash(f"Sprint {sprint.name} created", "success")
    return redirect(url_for("sprints.index", project_id=project_id))


@sprints_bp.post("/<int:sprint_id>/issues")
@require_owner
def add_issues(project_id: int, sprint_id: int):
    """add the checked issues that are in no sprint to a planned sprint (US7.2)."""
    service = _service(project_id)
    form = AddIssuesForm()
    form.issue_ids.choices = _issue_choices(service.list_unplanned_issues())
    if not form.validate_on_submit():
        flash("select issues that are in no sprint", "error")
        return redirect(url_for("sprints.index", project_id=project_id))
    try:
        service.add_issues(sprint_id, form.issue_ids.data)
    except ValidationError as err:
        flash(str(err), "error")
    return redirect(url_for("sprints.index", project_id=project_id))


@sprints_bp.post("/<int:sprint_id>/start")
@require_owner
def start(project_id: int, sprint_id: int):
    """start a planned sprint; a second active sprint is refused (US7.3)."""
    if SprintActionForm().validate_on_submit():
        try:
            _service(project_id).start_sprint(sprint_id)
        except ValidationError as err:
            flash(str(err), "error")
    return redirect(url_for("sprints.index", project_id=project_id))


@sprints_bp.post("/<int:sprint_id>/complete")
@require_owner
def complete(project_id: int, sprint_id: int):
    """complete an active sprint and return its unfinished issues (US7.4)."""
    if SprintActionForm().validate_on_submit():
        try:
            _service(project_id).complete_sprint(sprint_id)
        except ValidationError as err:
            flash(str(err), "error")
    return redirect(url_for("sprints.index", project_id=project_id))
