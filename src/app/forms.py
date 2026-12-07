"""
flask-wtf forms for user input, with validators that mirror the acceptance criteria.

Authors: Juan De La Garza, Aden Lytle, bessarabian
"""

from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    PasswordField,
    SelectField,
    SelectMultipleField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, Regexp, ValidationError
from wtforms.widgets import CheckboxInput, ListWidget

from .models import ISSUE_STATUSES, ISSUE_TYPES, PRIORITIES, STORY_POINTS

UNASSIGNED = 0


class SprintForm(FlaskForm):
    """create a sprint with a name and an end date after its start date (US7.1)."""

    name = StringField("Name", validators=[DataRequired(), Length(max=100)])
    start_date = DateField("Start date", validators=[DataRequired()])
    end_date = DateField("End date", validators=[DataRequired()])
    submit = SubmitField("Create sprint")

    def validate_end_date(self, field):
        """reject an end date on or before the start date."""
        if self.start_date.data and field.data and field.data <= self.start_date.data:
            raise ValidationError("end date must be after start date")


class AddIssuesForm(FlaskForm):
    """pick issues that are in no sprint to add to a planned sprint (US7.2)."""

    issue_ids = SelectMultipleField(
        "Issues",
        coerce=int,
        option_widget=CheckboxInput(),
        widget=ListWidget(prefix_label=False),
    )
    submit = SubmitField("Add to sprint")


class SprintActionForm(FlaskForm):
    """a button-only form, so start and complete carry a csrf token."""

    submit = SubmitField("Go")


class ProjectForm(FlaskForm):
    """create a project with a name and a key of 2-6 uppercase letters (US3)."""

    name = StringField(
        "Name",
        validators=[
            DataRequired(message="project name is required"),
            Length(max=120, message="project name must be at most 120 characters"),
        ],
    )
    key = StringField(
        "Key",
        validators=[
            DataRequired(message="key must be 2-6 uppercase letters"),
            Regexp(r"^[A-Z]{2,6}$", message="key must be 2-6 uppercase letters"),
        ],
    )
    submit = SubmitField("Create project")


class LoginForm(FlaskForm):
    """log in with a username and password (US2.1, US2.2)."""

    username = StringField("Username", validators=[DataRequired(), Length(max=80)])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")


class StatusForm(FlaskForm):
    """change an issue's status from its board card (US6.3)."""

    status = SelectField("Status", choices=list(ISSUE_STATUSES))
    submit = SubmitField("Move")


def optional_int(value):
    """turn a submitted select value into an int, or none when it is left blank.

    text that is not a number is returned as is, so the field's own validator names it.
    """
    if value in (None, "", "None"):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return value


class IssueForm(FlaskForm):
    """create or edit a backlog issue (US5.1, US5.2, US5.3).

    the route fills assignee_id.choices with the project's members only (US5.5).
    """

    title = StringField(
        "Title",
        validators=[
            DataRequired(message="title is required"),
            Length(max=200, message="title must be at most 200 characters"),
        ],
    )
    description = TextAreaField("Description")
    issue_type = SelectField(
        "Type", choices=[(value, value.capitalize()) for value in ISSUE_TYPES]
    )
    priority = SelectField(
        "Priority",
        choices=[(value, value.capitalize()) for value in PRIORITIES],
        default="medium",
    )
    story_points = SelectField(
        "Story points",
        choices=[("", "-")] + [(points, str(points)) for points in STORY_POINTS],
        coerce=optional_int,
        validate_choice=False,
    )
    assignee_id = SelectField("Assignee", coerce=int, default=UNASSIGNED)
    submit = SubmitField("Save issue")

    def validate_story_points(self, field):
        """accept no points, or only 1, 2, 3, 5, 8 or 13."""
        if field.data is not None and field.data not in STORY_POINTS:
            raise ValidationError("story points must be one of 1, 2, 3, 5, 8, 13")

    def set_assignees(self, users) -> None:
        """offer unassigned plus the given users as the assignee choices."""
        self.assignee_id.choices = [(UNASSIGNED, "Unassigned")] + [
            (user.id, user.username) for user in users
        ]


class ConfirmForm(FlaskForm):
    """a button-only form that confirms a destructive action, such as a delete."""

    submit = SubmitField("Delete")


class AddMemberForm(FlaskForm):
    """add a registered user to a project by username (US4.1)."""

    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Enter a username"),
            Length(max=80, message="Username is too long"),
        ],
    )
    submit = SubmitField("Add member")


class RemoveMemberForm(FlaskForm):
    """a button-only form, so removing a member carries a csrf token (US4.3)."""

    submit = SubmitField("Remove")


def any_choice(label: str, values) -> list:
    """return an "any" choice followed by one choice per allowed value."""
    return [("", label)] + [(value, value.capitalize()) for value in values]


class SearchForm(FlaskForm):
    """filter a project's issues by assignee, type, priority and status (US9.1, US9.2).

    it is sent by get so a search can be bookmarked, so it carries no csrf token. the
    route fills assignee_id.choices with the project's members only.
    """

    class Meta:
        """searching changes nothing, so the get form needs no csrf token."""

        csrf = False

    assignee_id = SelectField("Assignee", coerce=optional_int, validate_choice=False)
    issue_type = SelectField(
        "Type", choices=any_choice("Any type", ISSUE_TYPES), default=""
    )
    priority = SelectField(
        "Priority", choices=any_choice("Any priority", PRIORITIES), default=""
    )
    status = SelectField(
        "Status",
        choices=[("", "Any status")] + [(value, value) for value in ISSUE_STATUSES],
        default="",
    )

    def validate_assignee_id(self, field):
        """accept any assignee, unassigned, or a user id; the service checks membership."""
        if field.data is not None and not isinstance(field.data, int):
            raise ValidationError("choose an assignee from the list")

    def set_assignees(self, users) -> None:
        """offer any, unassigned and the given users as the assignee choices."""
        self.assignee_id.choices = [("", "Any assignee"), (UNASSIGNED, "Unassigned")] + [
            (user.id, user.username) for user in users
        ]
