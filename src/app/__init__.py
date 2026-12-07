"""
application factory, user loader, error handlers and seed hook for taskboard.

Authors: Isabella Eaton, Juan De La Garza, Aden Lytle
"""

from flask import Flask
from .config import Config
from .extensions import csrf, db, login_manager
from .models import User
from .routes import main_bp, members_bp, projects_bp, sprints_bp
from .routes import project_create_bp
from .routes import auth_bp
from .routes import board_bp
from .routes import issues_bp
from .routes.comments import comments_bp
from .routes.my_work import my_work_bp
from .routes.search import search_bp
from .seeds import seed_database
from .services.errors import DomainError, ForbiddenError, NotFoundError, ValidationError


@login_manager.user_loader
def load_user(user_id: str):
    """load a user record by primary key string for flask-login."""
    if not user_id or not user_id.isdigit():
        return None
    return db.session.get(User, int(user_id))


def create_app(config_class=Config) -> Flask:
    """create and configure the flask application instance."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(main_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(members_bp)
    app.register_blueprint(sprints_bp)
    app.register_blueprint(project_create_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(board_bp)
    app.register_blueprint(issues_bp)
    app.register_blueprint(comments_bp)
    app.register_blueprint(my_work_bp)
    app.register_blueprint(search_bp)

    @app.errorhandler(ForbiddenError)
    def handle_forbidden(err):
        return str(err) or "Forbidden", 403

    @app.errorhandler(NotFoundError)
    def handle_not_found(err):
        return str(err) or "Not Found", 404

    @app.errorhandler(ValidationError)
    def handle_validation(err):
        return str(err) or "Invalid input", 400

    @app.errorhandler(DomainError)
    def handle_domain_error(err):
        return str(err) or "Request failed", 400

    with app.app_context():
        db.create_all()
        if app.config.get("AUTO_SEED", True):
            seed_database()

    return app
