"""
domain exception hierarchy shared across service and route layers.

Authors: Isabella Eaton
"""


class DomainError(Exception):
    """base exception for taskboard domain errors."""


class ValidationError(DomainError):
    """raised when input or state fails domain validation."""


class ForbiddenError(DomainError):
    """raised when a user is not allowed to perform an action."""


class NotFoundError(DomainError):
    """raised when a requested record does not exist."""
