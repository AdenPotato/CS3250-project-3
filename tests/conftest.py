"""
pytest fixtures for application setup, database cleanup and authenticated role clients.

Authors: Isabella Eaton
"""

import os
import pytest
from app import create_app
from app.extensions import db as _db
from app.models import User


class TestConfig:
    """test configuration using postgresql from environment or local default."""

    TESTING = True
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret-key"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "TEST_DATABASE_URL",
        os.environ.get(
            "DATABASE_URL",
            "postgresql+psycopg://taskboard:taskboard@localhost:5432/taskboard",
        ),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    AUTO_SEED = True


@pytest.fixture()
def app():
    """create app instance with seeded tables and tear down data after each test."""
    application = create_app(TestConfig)
    yield application
    with application.app_context():
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    """return a flask test client."""
    return app.test_client()


@pytest.fixture()
def auth_client(app, client):
    """return a helper that logs in a seeded user by username."""

    def _as(username: str):
        with app.app_context():
            user = User.query.filter_by(username=username).first()
            assert user is not None
            uid = user.id
        with client.session_transaction() as sess:
            sess["_user_id"] = str(uid)
            sess["_fresh"] = True
        return client

    return _as
