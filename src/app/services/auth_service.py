"""
business rules for user registration (US1) and logging in (US2).

Authors: Aden Lytle, Isabella Eaton
"""

from ..repositories.user_repo import UserRepository
from .errors import ValidationError

INVALID_CREDENTIALS = "invalid username or password"
USERNAME_TAKEN = "username already taken"
EMAIL_REGISTERED = "email already registered"
MIN_PASSWORD_LENGTH = 8


class InvalidCredentialsError(ValidationError):
    """raised when the username is unknown or the password does not match (US2.2)."""

    def __init__(self):
        super().__init__(INVALID_CREDENTIALS)


class RegistrationError(ValidationError):
    """raised when registration input or uniqueness fails (US1.2, US1.3)."""

    def __init__(self, field_errors: dict):
        first_message = next(iter(field_errors.values()))
        super().__init__(first_message)
        self.field_errors = field_errors


class AuthService:
    """checks login credentials and registers new user accounts."""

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

    def register(self, username: str, email: str, password: str):
        """validate inputs and create a new user account (US1)."""
        clean_username = (username or "").strip()
        clean_email = (email or "").strip().lower()
        raw_password = password or ""

        field_errors = {}
        if not clean_username:
            field_errors["username"] = "username is required"
        if not clean_email:
            field_errors["email"] = "email is required"
        if not raw_password:
            field_errors["password"] = "password is required"
        elif len(raw_password) < MIN_PASSWORD_LENGTH:
            field_errors["password"] = "password must be at least 8 characters"

        if field_errors:
            raise RegistrationError(field_errors)

        if self.users.get_by_username(clean_username) is not None:
            raise RegistrationError({"username": USERNAME_TAKEN})

        if self.users.get_by_email(clean_email) is not None:
            raise RegistrationError({"email": EMAIL_REGISTERED})

        return self.users.create(
            username=clean_username,
            email=clean_email,
            password=raw_password,
        )
