"""
pytest fixtures for application setup, database cleanup and authenticated role clients.

Authors: Isabella Eaton, Juan De La Garza
"""

import os
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from app import create_app
from app.extensions import db as _db
from app.models import User

DEFAULT_DATABASE_URL = "postgresql+psycopg://taskboard:taskboard@localhost:5432/taskboard"


def resolve_test_database_url() -> str:
    """return TEST_DATABASE_URL, or the app database name with a _test suffix.

    tests drop every table after each run, so they must never point at the app database.
    """
    explicit = os.environ.get("TEST_DATABASE_URL")
    if explicit:
        return explicit
    app_url = make_url(os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL))
    return app_url.set(database=f"{app_url.database}_test").render_as_string(
        hide_password=False
    )


def ensure_database_exists(url: str) -> None:
    """create the test database on first use through the postgres maintenance database."""
    target = make_url(url)
    admin = create_engine(target.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as conn:
            found = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": target.database},
            ).scalar()
            if not found:
                conn.execute(text(f'CREATE DATABASE "{target.database}"'))
    finally:
        admin.dispose()


class TestConfig:
    """test configuration pointing at a separate postgresql test database."""

    TESTING = True
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret-key"
    SQLALCHEMY_DATABASE_URI = resolve_test_database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    AUTO_SEED = True


@pytest.fixture()
def app():
    """create app instance with seeded tables and tear down data after each test."""
    ensure_database_exists(TestConfig.SQLALCHEMY_DATABASE_URI)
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
