"""
data access queries for user accounts.

Authors: Aden Lytle
"""

from ..models import User


class UserRepository:
    """queries for user entities."""

    @staticmethod
    def get_by_username(username: str):
        """return the user with exactly this username, or none."""
        return User.query.filter_by(username=username).first()
