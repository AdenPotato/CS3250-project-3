"""
shared authorization decorators for project member and owner access checks.

Authors: Isabella Eaton, Juan De La Garza
"""

from functools import wraps
from flask import abort
from flask_login import current_user, login_required
from .models import ROLE_OWNER, ProjectMember


def get_membership(project_id: int, user_id: int):
    """return the membership record for a user in a project, if any."""
    return ProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first()


def require_member(view_func):
    """allow access only to authenticated members of the project."""

    @wraps(view_func)
    @login_required
    def wrapped(project_id: int, *args, **kwargs):
        membership = get_membership(project_id, current_user.id)
        if membership is None:
            abort(403)
        return view_func(project_id, *args, **kwargs)

    return wrapped


def require_owner(view_func):
    """allow access only to authenticated owners of the project."""

    @wraps(view_func)
    @login_required
    def wrapped(project_id: int, *args, **kwargs):
        membership = get_membership(project_id, current_user.id)
        if membership is None or membership.role != ROLE_OWNER:
            abort(403)
        return view_func(project_id, *args, **kwargs)

    return wrapped
