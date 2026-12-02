"""
sqlalchemy domain models for users, projects, memberships, sprints, issues and comments.

Authors: Isabella Eaton
"""

from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from .extensions import db


def utcnow():
    """return the current utc timestamp."""
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    """application user account."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    memberships = db.relationship(
        "ProjectMember", back_populates="user", cascade="all, delete-orphan"
    )
    assigned_issues = db.relationship(
        "Issue", back_populates="assignee", foreign_keys="Issue.assignee_id"
    )
    comments = db.relationship(
        "Comment", back_populates="author", cascade="all, delete-orphan"
    )

    def set_password(self, raw_password):
        """hash and store the user password using pbkdf2."""
        self.password_hash = generate_password_hash(
            raw_password, method="pbkdf2:sha256"
        )

    def check_password(self, raw_password: str) -> bool:
        """verify a plain-text password against the stored hash."""
        return check_password_hash(self.password_hash, raw_password)


class Project(db.Model):
    """project workspace owned and worked on by members."""

    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    key = db.Column(db.String(6), unique=True, nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    members = db.relationship(
        "ProjectMember", back_populates="project", cascade="all, delete-orphan"
    )
    sprints = db.relationship(
        "Sprint", back_populates="project", cascade="all, delete-orphan"
    )
    issues = db.relationship(
        "Issue", back_populates="project", cascade="all, delete-orphan"
    )


class ProjectMember(db.Model):
    """association linking a user to a project with an owner or member role."""

    __tablename__ = "project_members"
    __table_args__ = (db.UniqueConstraint("project_id", "user_id", name="uq_project_user"),)

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    role = db.Column(db.String(20), default="member", nullable=False)
    joined_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    project = db.relationship("Project", back_populates="members")
    user = db.relationship("User", back_populates="memberships")


class Sprint(db.Model):
    """time-boxed iteration within a project."""

    __tablename__ = "sprints"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default="Planned", nullable=False)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)

    project = db.relationship("Project", back_populates="sprints")
    issues = db.relationship("Issue", back_populates="sprint")


class Issue(db.Model):
    """story, bug, or task tracked in a project backlog or sprint."""

    __tablename__ = "issues"
    __table_args__ = (
        db.UniqueConstraint("project_id", "issue_number", name="uq_project_issue_num"),
    )

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False)
    sprint_id = db.Column(db.Integer, db.ForeignKey("sprints.id"), nullable=True)
    assignee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    issue_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    issue_type = db.Column(db.String(20), default="task", nullable=False)
    priority = db.Column(db.String(20), default="medium", nullable=False)
    status = db.Column(db.String(20), default="To Do", nullable=False)
    story_points = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    project = db.relationship("Project", back_populates="issues")
    sprint = db.relationship("Sprint", back_populates="issues")
    assignee = db.relationship(
        "User", back_populates="assigned_issues", foreign_keys=[assignee_id]
    )
    comments = db.relationship(
        "Comment", back_populates="issue", cascade="all, delete-orphan"
    )

    @property
    def issue_key(self) -> str:
        """return the formatted issue identifier such as WEB-1."""
        prefix = self.project.key if self.project else "TSK"
        return f"{prefix}-{self.issue_number}"


class Comment(db.Model):
    """discussion note attached to an issue."""

    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(db.Integer, db.ForeignKey("issues.id"), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    issue = db.relationship("Issue", back_populates="comments")
    author = db.relationship("User", back_populates="comments")
