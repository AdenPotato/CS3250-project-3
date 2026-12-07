"""
search page routes: filter a project's issues by assignee, type, priority and status (US9).

Authors: Aden Lytle
"""

from flask import Blueprint, render_template, request
from flask_login import current_user

from ..authz import require_member
from ..forms import UNASSIGNED, SearchForm
from ..services.errors import ValidationError
from ..services.search_service import SearchFilters, SearchService

search_bp = Blueprint("search", __name__, url_prefix="/projects/<int:project_id>")


def _filters_from(form: SearchForm) -> SearchFilters:
    """turn a validated search form into the filters the service checks."""
    assignee = form.assignee_id.data
    return SearchFilters(
        assignee_id=None if assignee in (None, UNASSIGNED) else assignee,
        unassigned=assignee == UNASSIGNED,
        issue_type=form.issue_type.data or None,
        priority=form.priority.data or None,
        status=form.status.data or None,
    )


def _render(service: SearchService, form: SearchForm, issues, status: int = 200):
    """render the search page with its filters and the matching issues."""
    page = render_template(
        "search/index.html",
        title="Search",
        project=service.project(),
        form=form,
        issues=issues,
    )
    return page, status


@search_bp.get("/search")
@require_member
def index(project_id: int):
    """show the project's issues, narrowed to those matching every chosen filter (US9)."""
    service = SearchService(project_id, current_user.id)
    form = SearchForm(request.args)
    form.set_assignees(service.list_assignees())
    if not form.validate():
        return _render(service, form, [], status=400)
    try:
        issues = service.search(_filters_from(form))
    except ValidationError as err:
        form.form_errors.append(str(err))
        return _render(service, form, [], status=400)
    return _render(service, form, issues)
