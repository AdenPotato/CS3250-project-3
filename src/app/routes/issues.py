"""
backlog page routes: list, create, edit and delete issues (US5).

Authors: Aden Lytle
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from ..authz import require_member
from ..forms import UNASSIGNED, ConfirmForm, IssueForm
from ..services.errors import ValidationError
from ..services.issue_service import IssueDraft, IssueService

issues_bp = Blueprint("issues", __name__, url_prefix="/projects/<int:project_id>")


def _service(project_id: int) -> IssueService:
    """return the issue service acting as the signed-in user."""
    return IssueService(project_id, current_user.id)


def _draft_from(form: IssueForm) -> IssueDraft:
    """turn a validated issue form into the draft the service checks."""
    assignee = form.assignee_id.data
    return IssueDraft(
        title=form.title.data,
        issue_type=form.issue_type.data,
        priority=form.priority.data,
        description=form.description.data or "",
        story_points=form.story_points.data,
        assignee_id=None if assignee == UNASSIGNED else assignee,
    )


def _form_data(issue) -> dict:
    """return an issue's current values in the shape the issue form expects."""
    return {
        "title": issue.title,
        "description": issue.description,
        "issue_type": issue.issue_type,
        "priority": issue.priority,
        "story_points": issue.story_points,
        "assignee_id": issue.assignee_id or UNASSIGNED,
    }


def _show_error(form: IssueForm, err: ValidationError) -> None:
    """put a service error beside its field, or above the form when it has none."""
    field = getattr(form, getattr(err, "field", ""), None)
    if field is not None:
        field.errors = list(field.errors) + [str(err)]
    else:
        form.form_errors.append(str(err))


def _render_form(service: IssueService, form: IssueForm, issue=None, status: int = 200):
    """render the create or edit page for an issue."""
    page = render_template(
        "issues/form.html",
        title=f"Edit {issue.issue_key}" if issue else "New issue",
        project=service.project(),
        form=form,
        issue=issue,
    )
    return page, status


@issues_bp.get("/backlog")
@require_member
def backlog(project_id: int):
    """show the project's issues that are in no sprint (US5.1, US5.6)."""
    service = _service(project_id)
    return render_template(
        "issues/backlog.html",
        title="Backlog",
        project=service.project(),
        issues=service.list_backlog(),
    )


@issues_bp.route("/issues/new", methods=["GET", "POST"])
@require_member
def create(project_id: int):
    """create an issue, or re-show the form with errors beside its fields (US5.1, US5.2)."""
    service = _service(project_id)
    form = IssueForm()
    form.set_assignees(service.list_assignees())
    if not form.validate_on_submit():
        return _render_form(service, form, status=400 if form.is_submitted() else 200)
    try:
        issue = service.create_issue(_draft_from(form))
    except ValidationError as err:
        _show_error(form, err)
        return _render_form(service, form, status=400)
    flash(f"Issue {issue.issue_key} created", "success")
    return redirect(url_for("issues.backlog", project_id=project_id))


@issues_bp.route("/issues/<int:issue_id>/edit", methods=["GET", "POST"])
@require_member
def edit(project_id: int, issue_id: int):
    """edit an issue's fields and return to the backlog (US5.3)."""
    service = _service(project_id)
    issue = service.get_issue(issue_id)
    form = IssueForm() if request.method == "POST" else IssueForm(data=_form_data(issue))
    form.set_assignees(service.list_assignees())
    if not form.validate_on_submit():
        return _render_form(service, form, issue, status=400 if form.is_submitted() else 200)
    try:
        service.update_issue(issue_id, _draft_from(form))
    except ValidationError as err:
        _show_error(form, err)
        return _render_form(service, form, issue, status=400)
    flash(f"Issue {issue.issue_key} updated", "success")
    return redirect(url_for("issues.backlog", project_id=project_id))


@issues_bp.route("/issues/<int:issue_id>/delete", methods=["GET", "POST"])
@require_member
def delete(project_id: int, issue_id: int):
    """ask to confirm a delete, then delete the issue on the confirmed post (US5.4)."""
    service = _service(project_id)
    form = ConfirmForm()
    if not form.validate_on_submit():
        return render_template(
            "issues/confirm_delete.html",
            title="Delete issue",
            project=service.project(),
            issue=service.get_issue(issue_id),
            form=form,
        )
    key = service.delete_issue(issue_id)
    flash(f"Issue {key} deleted", "success")
    return redirect(url_for("issues.backlog", project_id=project_id))
