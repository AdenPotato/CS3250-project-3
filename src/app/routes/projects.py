"""
blueprint for project-scoped stub routes guarded by the shared member and owner checks.

every stub it held has been replaced by its story's own blueprint, so it has no routes.

Authors: Isabella Eaton, Juan De La Garza, Aden Lytle
"""

from flask import Blueprint

projects_bp = Blueprint("projects", __name__, url_prefix="/projects/<int:project_id>")
