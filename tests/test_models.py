"""
white-box tests for the database constraints the user stories rely on.

Authors: Juan De La Garza
"""

from datetime import date, timedelta

import pytest
from sqlalchemy.exc import DataError, IntegrityError

from app.extensions import db
from app.models import Issue, Project, Sprint
from app.repositories import ProjectRepository


def seeded_project():
    """return the seeded WEB project."""
    return Project.query.filter_by(key="WEB").one()


def add_and_expect_rejection(record):
    """flush a record and assert the database rejects it, then roll back."""
    db.session.add(record)
    with pytest.raises((IntegrityError, DataError)):
        db.session.flush()
    db.session.rollback()


def test_allocate_issue_number_continues_after_seeds(app):
    """the counter hands out the next number after the seeded issues (US5.1)."""
    with app.app_context():
        project = ProjectRepository.get_for_update(seeded_project().id)
        first = project.allocate_issue_number()
        second = project.allocate_issue_number()
        assert (first, second) == (5, 6)


def test_duplicate_issue_number_rejected(app):
    """two issues in one project cannot share a number, so WEB-1 is never reused."""
    with app.app_context():
        project = seeded_project()
        add_and_expect_rejection(
            Issue(project_id=project.id, issue_number=1, title="Duplicate")
        )


@pytest.mark.parametrize("points", [0, 4, 21])
def test_invalid_story_points_rejected(app, points):
    """story points outside 1, 2, 3, 5, 8, 13 are rejected (US5.2)."""
    with app.app_context():
        project = seeded_project()
        add_and_expect_rejection(
            Issue(
                project_id=project.id,
                issue_number=project.allocate_issue_number(),
                title="Bad points",
                story_points=points,
            )
        )


@pytest.mark.parametrize("key", ["W", "web", "TOOLONGK", "W3B"])
def test_invalid_project_key_rejected(app, key):
    """a project key must be 2-6 uppercase letters (US3.1)."""
    with app.app_context():
        add_and_expect_rejection(Project(name="Bad key", key=key))


@pytest.mark.parametrize("days", [0, -1])
def test_sprint_end_must_follow_start(app, days):
    """a sprint's end date must be after its start date (US7.1)."""
    with app.app_context():
        today = date.today()
        add_and_expect_rejection(
            Sprint(
                project_id=seeded_project().id,
                name="Backwards",
                start_date=today,
                end_date=today + timedelta(days=days),
            )
        )


def test_second_active_sprint_rejected(app):
    """a project can have at most one active sprint (US7.3)."""
    with app.app_context():
        project = seeded_project()
        today = date.today()
        db.session.add(
            Sprint(
                project_id=project.id,
                name="Active one",
                status="Active",
                start_date=today,
                end_date=today + timedelta(days=7),
            )
        )
        db.session.flush()
        add_and_expect_rejection(
            Sprint(
                project_id=project.id,
                name="Active two",
                status="Active",
                start_date=today,
                end_date=today + timedelta(days=7),
            )
        )


def test_unknown_issue_status_rejected(app):
    """issue status must be To Do, In Progress or Done."""
    with app.app_context():
        project = seeded_project()
        add_and_expect_rejection(
            Issue(
                project_id=project.id,
                issue_number=project.allocate_issue_number(),
                title="Bad status",
                status="Blocked",
            )
        )
