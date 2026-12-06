"""
flask-wtf forms shared by the taskboard blueprints.

Authors: bessarabian
"""

from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length


class AddMemberForm(FlaskForm):
    """form for adding a registered user to a project by username."""

    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Enter a username"),
            Length(max=80, message="Username is too long"),
        ],
    )
    submit = SubmitField("Add member")
