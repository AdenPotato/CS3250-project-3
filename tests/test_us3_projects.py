"""
tests for US3 create a project: one test per acceptance criterion, plus service unit tests.

Authors: Aden Lytle
"""

import pytest

from app.models import ROLE_OWNER, Project, ProjectMember, User
from app.services.project_service import (
    KEY_FORMAT,
    KEY_IN_USE,
    NAME_REQUIRED,
    ProjectFieldError,
    ProjectService,
)

NEW_URL = "/projects/new"


def user_id(app, username: str) -> int:
    """return a seeded user's id by username."""
    with app.app_context():
        return User.query.filter_by(username=username).one().id


def project_count(app) -> int:
    """return how many projects exist."""
    with app.app_context():
        return Project.query.count()


def create_project(client, name="Mobile App", key="MOB"):
    """post the create-project form."""
    return client.post(NEW_URL, data={"name": name, "key": key})


# US3.1 - create a project and own it


def test_us3_1_create_project_appears_on_dashboard_as_owner(app, auth_client):
    """a valid name and unique key create a project listed on the dashboard, owned by me."""
    client = auth_client("jordan")
    response = create_project(client, name="Mobile App", key="MOB")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    page = client.get("/").get_data(as_text=True)
    assert "Mobile App" in page
    assert "MOB" in page
    with app.app_context():
        project = Project.query.filter_by(key="MOB").one()
        membership = ProjectMember.query.filter_by(
            project_id=project.id, user_id=user_id(app, "jordan")
        ).one()
        assert membership.role == ROLE_OWNER
        assert ProjectMember.query.filter_by(project_id=project.id).count() == 1


@pytest.mark.parametrize("key", ["AB", "ABCDEF"])
def test_us3_1_key_length_boundaries_accepted(app, auth_client, key):
    """keys of exactly 2 and exactly 6 uppercase letters are valid."""
    client = auth_client("jordan")
    assert create_project(client, name=f"Project {key}", key=key).status_code == 302
    with app.app_context():
        assert Project.query.filter_by(key=key).count() == 1


def test_us3_1_create_page_requires_login(client):
    """a signed-out visitor is sent away instead of seeing the form."""
    response = client.get(NEW_URL)
    assert response.status_code in (302, 401)
    assert create_project(client).status_code in (302, 401)


def test_us3_1_dashboard_links_to_create_page(auth_client):
    """the dashboard links to the create-project page, which shows both fields."""
    client = auth_client("jordan")
    page = client.get("/").get_data(as_text=True)
    assert 'id="new-project-link"' in page
    assert NEW_URL in page
    form_page = client.get(NEW_URL)
    assert form_page.status_code == 200
    assert 'id="project-name"' in form_page.get_data(as_text=True)
    assert 'id="project-key"' in form_page.get_data(as_text=True)


# US3.2 - duplicate key


def test_us3_2_duplicate_key_rejected(app, auth_client):
    """a key another project uses shows the message and creates nothing."""
    client = auth_client("jordan")
    before = project_count(app)
    response = create_project(client, name="Another Web", key="WEB")
    assert response.status_code == 400
    assert KEY_IN_USE in response.get_data(as_text=True)
    assert 'id="project-key-error"' in response.get_data(as_text=True)
    assert project_count(app) == before


def test_us3_2_service_refuses_duplicate_key(app):
    """the service itself refuses a taken key, not just the page."""
    with app.app_context():
        service = ProjectService(user_id(app, "jordan"))
        with pytest.raises(ProjectFieldError, match=KEY_IN_USE) as caught:
            service.create_project("Another Web", "WEB")
        assert caught.value.field == "key"
        assert Project.query.filter_by(name="Another Web").first() is None


# US3.3 - invalid name or key


@pytest.mark.parametrize("name", ["", "   "])
def test_us3_3_empty_name_rejected(app, auth_client, name):
    """an empty name is flagged on the name field and creates nothing."""
    client = auth_client("jordan")
    before = project_count(app)
    response = create_project(client, name=name, key="NEW")
    page = response.get_data(as_text=True)
    assert response.status_code == 400
    assert 'id="project-name-error"' in page
    assert NAME_REQUIRED in page
    assert project_count(app) == before


@pytest.mark.parametrize("key", ["", "A", "ABCDEFG", "web", "Web", "AB1", "A-B"])
def test_us3_3_invalid_key_rejected(app, auth_client, key):
    """a key that is not 2-6 uppercase letters is flagged on the key field."""
    client = auth_client("jordan")
    before = project_count(app)
    response = create_project(client, name="Bad Key", key=key)
    page = response.get_data(as_text=True)
    assert response.status_code == 400
    assert 'id="project-key-error"' in page
    assert KEY_FORMAT in page
    assert 'id="project-name-error"' not in page
    assert project_count(app) == before


@pytest.mark.parametrize(
    "name, key, field",
    [("", "NEW", "name"), ("Okay", "new", "key"), ("Okay", "TOOLONG", "key")],
)
def test_us3_3_service_names_invalid_field(app, name, key, field):
    """the service rejects bad input on its own and says which field is wrong."""
    with app.app_context():
        service = ProjectService(user_id(app, "jordan"))
        with pytest.raises(ProjectFieldError) as caught:
            service.create_project(name, key)
        assert caught.value.field == field
    assert project_count(app) == 1
