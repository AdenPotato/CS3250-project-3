"""
foundation tests for seed data, dashboard views, role authorization and stub routes.

Authors: Isabella Eaton, Juan De La Garza, Aden Lytle
"""

from app.models import Issue, Project, Sprint, User


def test_seed_data_populated(app):
    """verify seed records exist across users, project, sprint and issues."""
    with app.app_context():
        assert User.query.count() == 3
        assert Project.query.count() == 1
        assert Sprint.query.count() == 1
        assert Issue.query.count() == 4


def test_dashboard_lists_user_projects(auth_client):
    """verify project member sees assigned project on dashboard."""
    c = auth_client("alex")
    resp = c.get("/")
    assert resp.status_code == 200
    assert b"TaskBoard Core" in resp.data


def test_dashboard_empty_state(auth_client):
    """verify user with no projects sees the empty state message."""
    c = auth_client("jordan")
    resp = c.get("/")
    assert resp.status_code == 200
    assert b"You have no projects yet" in resp.data


def test_non_member_denied_403_on_project_routes(auth_client):
    """verify non-members receive 403 on project pages."""
    c = auth_client("jordan")
    for path in (
        "/projects/1/board",
        "/projects/1/backlog",
        "/projects/1/search",
        "/projects/1/members",
        "/projects/1/sprints",
    ):
        assert c.get(path).status_code == 403


def test_member_denied_403_on_owner_routes(auth_client):
    """verify non-owner members can view member pages but get 403 on owner pages."""
    c = auth_client("sam")
    assert c.get("/projects/1/board").status_code == 200
    assert c.get("/projects/1/members").status_code == 403
    assert c.get("/projects/1/sprints").status_code == 403


def test_top_level_nav_pages_are_real(auth_client):
    """verify the top-level navigation pages respond with 200 and are no longer stubs."""
    c = auth_client("alex")
    for path in ("/", "/my-work"):
        resp = c.get(path)
        assert resp.status_code == 200
        assert b"Coming soon" not in resp.data
