"""
data access queries for user accounts.

Authors: Aden Lytle, Isabella Eaton
"""

from ..extensions import db
from ..models import User


class UserRepository:
    """queries for user entities."""

    @staticmethod
    def get_by_username(username: str):
        """return the user with exactly this username, or none."""
        return User.query.filter_by(username=username).first()

    @staticmethod
    def get_by_email(email: str):
        """return the user with exactly this email, or none."""
        return User.query.filter_by(email=email).first()

    @staticmethod
    def create(username: str, email: str, password: str):
        """create and commit a new user with a hashed password."""
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user
