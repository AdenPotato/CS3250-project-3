"""
tests that every project's pages are reachable from the dashboard and the navigation.

Authors: Aden Lytle
"""

import pytest
from app.models import Project

PAGES = ("board", "backlog", "sprints", "members", "search")


def create_project(client, name="Mobile App", key="MOB"):
    """post the create-project form and return the new project's id."""
    response = client.post("/projects/new", data={"name": name, "key": key})
    assert response.status_code == 302
    return Project.query.filter_by(key=key).one().id


def test_dashboard_links_each_project_to_its_pages(app, auth_client):
    """a project I created gets links to its own pages on my dashboard."""
    client = auth_client("jordan")
    with app.app_context():
        project_id = create_project(client)
    page = client.get("/").get_data(as_text=True)
    for name in PAGES:
        assert f'href="/projects/{project_id}/{name}"' in page


@pytest.mark.parametrize("name", ["board", "backlog", "sprints", "members", "search"])
def test_owner_reaches_every_page_of_a_new_project(app, auth_client, name):
    """the owner of a new project can open each page the dashboard links to."""
    client = auth_client("jordan")
    with app.app_context():
        project_id = create_project(client)
    assert client.get(f"/projects/{project_id}/{name}").status_code == 200


def test_nav_points_at_the_current_project(app, auth_client):
    """inside a project, the navigation links go to that project, not project 1."""
    client = auth_client("jordan")
    with app.app_context():
        project_id = create_project(client)
    page = client.get(f"/projects/{project_id}/board").get_data(as_text=True)
    assert 'id="nav-project"' in page
    for name in PAGES:
        assert f'href="/projects/{project_id}/{name}"' in page
    assert 'href="/projects/1/' not in page


def test_nav_hides_project_links_outside_a_project(auth_client):
    """the dashboard and my work pages show no project links in the navigation."""
    client = auth_client("alex")
    for path in ("/", "/my-work"):
        page = client.get(path).get_data(as_text=True)
        assert 'id="nav-project"' not in page
        assert 'id="nav-board"' not in page
