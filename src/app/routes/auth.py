"""
login and logout routes (US2): the session starts and ends here.

Authors: Aden Lytle
"""

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_user, logout_user

from ..forms import LoginForm
from ..services.auth_service import AuthService, InvalidCredentialsError

auth_bp = Blueprint("auth", __name__)


def _render_login(form: LoginForm, error=None):
    """render the login page with its form and an optional credentials error."""
    return render_template("auth/login.html", title="Log in", form=form, error=error)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """show the login form, and start a session on correct credentials (US2.1, US2.2)."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if not form.validate_on_submit():
        return _render_login(form)
    try:
        user = AuthService().authenticate(form.username.data, form.password.data)
    except InvalidCredentialsError as err:
        return _render_login(form, error=str(err))
    login_user(user)
    return redirect(url_for("main.dashboard"))


@auth_bp.get("/logout")
def logout():
    """end the session and return to the login page (US2.4)."""
    logout_user()
    flash("You have been logged out", "info")
    return redirect(url_for("auth.login"))
