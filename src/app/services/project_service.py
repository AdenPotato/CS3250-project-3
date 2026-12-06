"""
business rules for creating a project with a unique key and its owner (US3).

Authors: Aden Lytle
"""

import re

from sqlalchemy.exc import IntegrityError

from ..models import Project
from ..repositories import ProjectRepository
from .errors import ValidationError

KEY_PATTERN = re.compile(r"^[A-Z]{2,6}$")
NAME_MAX_LENGTH = 120
KEY_IN_USE = "project key already in use"
KEY_FORMAT = "key must be 2-6 uppercase letters"
NAME_REQUIRED = "project name is required"
NAME_TOO_LONG = f"project name must be at most {NAME_MAX_LENGTH} characters"


class ProjectFieldError(ValidationError):
    """a validation error that names the form field it belongs to."""

    def __init__(self, field: str, message: str):
        super().__init__(message)
        self.field = field


class ProjectService:
    """project creation rules, enforced for a given acting user."""

    def __init__(self, user_id: int):
        self.user_id = user_id

    @staticmethod
    def _clean_name(name: str) -> str:
        """return the trimmed name, or raise if it is empty or too long (US3.3)."""
        name = (name or "").strip()
        if not name:
            raise ProjectFieldError("name", NAME_REQUIRED)
        if len(name) > NAME_MAX_LENGTH:
            raise ProjectFieldError("name", NAME_TOO_LONG)
        return name

    @staticmethod
    def _check_key(key: str) -> str:
        """return the key, or raise if it is malformed (US3.3) or taken (US3.2)."""
        key = key or ""
        if not KEY_PATTERN.fullmatch(key):
            raise ProjectFieldError("key", KEY_FORMAT)
        if ProjectRepository.key_exists(key):
            raise ProjectFieldError("key", KEY_IN_USE)
        return key

    def create_project(self, name: str, key: str) -> Project:
        """create a project and make the acting user its owner in one transaction (US3.1)."""
        name = self._clean_name(name)
        key = self._check_key(key)
        try:
            project = ProjectRepository.add_with_owner(name, key, self.user_id)
            ProjectRepository.commit()
        except IntegrityError as err:
            # another request took the key between the check and the insert
            ProjectRepository.rollback()
            raise ProjectFieldError("key", KEY_IN_USE) from err
        return project
