"""
idempotent database seed helper for users, projects, sprints, issues and comments.

Authors: Isabella Eaton
"""

from datetime import date, timedelta
from .extensions import db
from .models import Comment, Issue, Project, ProjectMember, Sprint, User


def seed_database() -> None:
    """populate initial records when the users table is empty."""
    if User.query.first() is not None:
        return

    owner = User(username="alex", email="alex@taskboard.local")
    owner.set_password("Password123!")

    member = User(username="sam", email="sam@taskboard.local")
    member.set_password("Password123!")

    solo = User(username="jordan", email="jordan@taskboard.local")
    solo.set_password("Password123!")

    db.session.add_all([owner, member, solo])
    db.session.flush()

    project = Project(
        name="TaskBoard Core",
        key="WEB",
        description="Seeded project for independent user story development.",
    )
    db.session.add(project)
    db.session.flush()

    db.session.add_all([
        ProjectMember(project_id=project.id, user_id=owner.id, role="owner"),
        ProjectMember(project_id=project.id, user_id=member.id, role="member"),
    ])

    today = date.today()
    sprint = Sprint(
        project_id=project.id,
        name="Sprint 1",
        status="Planned",
        start_date=today,
        end_date=today + timedelta(days=7),
    )
    db.session.add(sprint)
    db.session.flush()

    issue_todo = Issue(
        project_id=project.id,
        sprint_id=sprint.id,
        assignee_id=owner.id,
        issue_number=1,
        title="Define backlog workflow",
        description="Seeded To Do issue.",
        issue_type="story",
        priority="high",
        status="To Do",
        story_points=5,
    )
    issue_progress = Issue(
        project_id=project.id,
        sprint_id=sprint.id,
        assignee_id=member.id,
        issue_number=2,
        title="Build sprint board columns",
        description="Seeded In Progress issue.",
        issue_type="task",
        priority="medium",
        status="In Progress",
        story_points=3,
    )
    issue_done = Issue(
        project_id=project.id,
        sprint_id=None,
        assignee_id=owner.id,
        issue_number=3,
        title="Set up repository guidelines",
        description="Seeded Done backlog issue.",
        issue_type="bug",
        priority="low",
        status="Done",
        story_points=2,
    )
    db.session.add_all([issue_todo, issue_progress, issue_done])
    db.session.flush()

    db.session.add(
        Comment(
            issue_id=issue_progress.id,
            author_id=owner.id,
            body="Seeded initial comment for US8 testing.",
        )
    )
    db.session.commit()
