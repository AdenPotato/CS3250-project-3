"""
configuration settings loaded from environment variables for postgres and flask.

Authors: Isabella Eaton
"""

import os


class Config:
    """application configuration read from environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg://taskboard:taskboard@localhost:5432/taskboard",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    AUTO_SEED = os.environ.get("AUTO_SEED", "true").lower() in ("1", "true", "yes")
