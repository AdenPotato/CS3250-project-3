"""
project-scoped stub routes guarded by shared member and owner checks.

Authors: Isabella Eaton
"""

from flask import Blueprint, render_template, request
from ..authz import require_member, require_owner
from ..repositories import ProjectRepository

projects_bp = Blueprint("projects", __name__, url_prefix="/projects/<int:project_id>")


@projects_bp.get("/board")
@projects_bp.get("/backlog")
@projects_bp.get("/search")
@require_member
def member_coming_soon(project_id: int):
    """render a stub page for member-accessible project views."""
    project = ProjectRepository.get_by_id(project_id)
    return render_template(
        "coming_soon.html",
        project=project,
        route_path=request.path,
    )


@projects_bp.get("/members")
@projects_bp.get("/sprints")
@require_owner
def owner_coming_soon(project_id: int):
    """render a stub page for owner-only project management views."""
    project = ProjectRepository.get_by_id(project_id)
    return render_template(
        "coming_soon.html",
        project=project,
        route_path=request.path,
    )
