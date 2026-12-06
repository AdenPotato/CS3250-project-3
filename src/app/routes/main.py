"""
top-level routes for the dashboard, registration, and stub coming-soon pages.

Authors: Isabella Eaton
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from ..repositories import ProjectRepository
from ..services import AuthService, RegistrationError

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
@login_required
def dashboard():
    """render the current user's project dashboard."""
    projects = ProjectRepository.list_for_user(current_user.id)
    return render_template("dashboard.html", projects=projects)


@main_bp.route("/register", methods=["GET", "POST"])
def register():
    """render registration form and create a new user account."""
    field_errors = {}
    form_data = {"username": "", "email": ""}

    if request.method == "POST":
        form_data["username"] = request.form.get("username", "")
        form_data["email"] = request.form.get("email", "")
        password = request.form.get("password", "")

        try:
            AuthService().register(
                username=form_data["username"],
                email=form_data["email"],
                password=password,
            )
        except RegistrationError as exc:
            field_errors = exc.field_errors
            for message in field_errors.values():
                flash(message, "error")
        else:
            flash("Account created. Please log in.", "success")
            return redirect(url_for("auth.login"))

    return render_template(
        "register.html",
        form_data=form_data,
        field_errors=field_errors,
    )


@main_bp.get("/my-work")
def coming_soon():
    """render a stub coming-soon page for unimplemented top-level routes."""
    return render_template("coming_soon.html", route_path=request.path)
