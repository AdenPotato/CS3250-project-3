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
)
from wtforms.validators import DataRequired, Length, Regexp, ValidationError
from wtforms.widgets import CheckboxInput, ListWidget

from .models import ISSUE_STATUSES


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
