"""
sqlalchemy domain models for users, projects, memberships, sprints, issues and comments.

Authors: Isabella Eaton, Juan De La Garza
"""

from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from .extensions import db

ROLE_OWNER = "owner"
ROLE_MEMBER = "member"
ROLES = (ROLE_OWNER, ROLE_MEMBER)
ISSUE_TYPES = ("story", "bug", "task")
PRIORITIES = ("low", "medium", "high")
ISSUE_STATUSES = ("To Do", "In Progress", "Done")
SPRINT_STATUSES = ("Planned", "Active", "Completed")
STORY_POINTS = (1, 2, 3, 5, 8, 13)


def allowed_values(column: str, values) -> db.CheckConstraint:
    """build a check constraint limiting a column to the given values."""
    listed = ", ".join(repr(v) for v in values)
    return db.CheckConstraint(f"{column} IN ({listed})", name=f"ck_{column}_allowed")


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
    __table_args__ = (db.CheckConstraint("key ~ '^[A-Z]{2,6}$'", name="ck_project_key_format"),)

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    key = db.Column(db.String(6), unique=True, nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    next_issue_number = db.Column(db.Integer, default=1, nullable=False)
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

    def allocate_issue_number(self) -> int:
        """return the next issue number and advance the counter.

        call it in the same transaction as the issue insert, on a project row
        loaded with ProjectRepository.get_for_update so concurrent creates wait.
        """
        number = self.next_issue_number
        self.next_issue_number = number + 1
        return number


class ProjectMember(db.Model):
    """association linking a user to a project with an owner or member role."""

    __tablename__ = "project_members"
    __table_args__ = (
        db.UniqueConstraint("project_id", "user_id", name="uq_project_user"),
        allowed_values("role", ROLES),
    )

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    role = db.Column(db.String(20), default=ROLE_MEMBER, nullable=False)
    joined_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    project = db.relationship("Project", back_populates="members")
    user = db.relationship("User", back_populates="memberships")


class Sprint(db.Model):
    """time-boxed iteration within a project."""

    __tablename__ = "sprints"
    __table_args__ = (
        db.CheckConstraint("end_date > start_date", name="ck_sprint_dates"),
        allowed_values("status", SPRINT_STATUSES),
        # at most one active sprint per project (US7.3); the service checks it first
        db.Index(
            "uq_one_active_sprint",
            "project_id",
            unique=True,
            postgresql_where=db.text("status = 'Active'"),
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default="Planned", nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    project = db.relationship("Project", back_populates="sprints")
    issues = db.relationship("Issue", back_populates="sprint")


class Issue(db.Model):
    """story, bug, or task tracked in a project backlog or sprint."""

    __tablename__ = "issues"
    __table_args__ = (
        db.UniqueConstraint("project_id", "issue_number", name="uq_project_issue_num"),
        allowed_values("issue_type", ISSUE_TYPES),
        allowed_values("priority", PRIORITIES),
        allowed_values("status", ISSUE_STATUSES),
        db.CheckConstraint(
            f"story_points IS NULL OR story_points IN {STORY_POINTS}",
            name="ck_issue_story_points",
        ),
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
