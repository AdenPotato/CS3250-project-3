"""
top-level routes for the dashboard and stub coming-soon pages.

Authors: Isabella Eaton
"""

from flask import Blueprint, render_template, request
from flask_login import current_user, login_required
from ..repositories import ProjectRepository

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
@login_required
def dashboard():
    """render the current user's project dashboard."""
    projects = ProjectRepository.list_for_user(current_user.id)
    return render_template("dashboard.html", projects=projects)


@main_bp.get("/login")
@main_bp.get("/register")
@main_bp.get("/logout")
@main_bp.get("/my-work")
def coming_soon():
    """render a stub coming-soon page for unimplemented top-level routes."""
    return render_template("coming_soon.html", route_path=request.path)
