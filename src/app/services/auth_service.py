"""
business rules for logging in: checking a username and password against the stored hash (US2).

Authors: Aden Lytle
"""

from ..repositories.user_repo import UserRepository
from .errors import ValidationError

INVALID_CREDENTIALS = "invalid username or password"


class InvalidCredentialsError(ValidationError):
    """raised when the username is unknown or the password does not match (US2.2)."""

    def __init__(self):
        super().__init__(INVALID_CREDENTIALS)


class AuthService:
    """checks login credentials; starting the session is left to the route."""

    def __init__(self, users=UserRepository):
        self.users = users

    def authenticate(self, username: str, password: str):
        """return the user whose username and password match.

        an unknown username and a wrong password raise the same error, so the
        page never reveals which usernames exist.
        """
        user = self.users.get_by_username((username or "").strip())
        if user is None or not user.check_password(password or ""):
            raise InvalidCredentialsError()
        return user
