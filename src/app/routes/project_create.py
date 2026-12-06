"""
create-project page: a form for a project name and key, owned by the creator (US3).

Authors: Aden Lytle
"""

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from ..forms import ProjectForm
from ..services.project_service import ProjectFieldError, ProjectService

project_create_bp = Blueprint("project_create", __name__)


def _render_form(form: ProjectForm, status: int = 200):
    """render the create-project page with the form and any field errors."""
    return render_template("projects/new.html", title="New project", form=form), status


@project_create_bp.route("/projects/new", methods=["GET", "POST"])
@login_required
def new():
    """show the form, or create the project and return to the dashboard."""
    form = ProjectForm()
    if not form.validate_on_submit():
        status = 400 if form.is_submitted() else 200
        return _render_form(form, status)
    try:
        ProjectService(current_user.id).create_project(form.name.data, form.key.data)
    except ProjectFieldError as err:
        getattr(form, err.field).errors.append(str(err))
        return _render_form(form, 400)
    return redirect(url_for("main.dashboard"))
