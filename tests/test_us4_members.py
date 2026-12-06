"""
acceptance and service tests for managing project members (US4).

Authors: bessarabian, Aden Lytle
"""

import re

import pytest

from app.models import Project, ProjectMember, User
from app.services.errors import ForbiddenError
from app.services.member_service import MemberService


def project_id(app) -> int:
    """return the seeded WEB project id."""
    with app.app_context():
        return Project.query.filter_by(key="WEB").one().id


def user_id(app, username: str) -> int:
    """return the seeded user id for a username."""
    with app.app_context():
        return User.query.filter_by(username=username).one().id


def membership_count(app, project_id: int) -> int:
    """return the number of memberships in a project."""
    with app.app_context():
        return ProjectMember.query.filter_by(project_id=project_id).count()


def remove_form_csrf_token(html: str) -> str:
    """return the csrf token rendered inside a remove form."""
    form = re.search(
        r'<form method="post" action="[^"]*/remove">(.*?)</form>', html, re.S
    )
    assert form is not None
    token = re.search(
        r'name="csrf_token" value="([^"]+)"', form.group(1)
    )
    assert token is not None
    return token.group(1)


def test_us4_1_owner_adds_registered_user_by_username(app, auth_client):
    """US4.1 adding a user shows them in the list and on their dashboard."""
    pid = project_id(app)
    jordan_id = user_id(app, "jordan")
    owner = auth_client("alex")

    response = owner.post(
        f"/projects/{pid}/members",
        data={"username": "jordan"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b'data-username="jordan"' in response.data
    with app.app_context():
        membership = ProjectMember.query.filter_by(
            project_id=pid, user_id=jordan_id
        ).one()
        assert membership.role == "member"

    dashboard = auth_client("jordan").get("/")
    assert dashboard.status_code == 200
    assert b"TaskBoard Core" in dashboard.data


def test_us4_2_unknown_username_shows_distinct_error_and_keeps_list(app, auth_client):
    """US4.2 an unknown username gets its own error and changes no membership."""
    pid = project_id(app)
    before = membership_count(app, pid)
    owner = auth_client("alex")

    response = owner.post(
        f"/projects/{pid}/members",
        data={"username": "missing-user"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"No registered user named &#34;missing-user&#34;" in response.data
    assert membership_count(app, pid) == before
    with app.app_context():
        assert User.query.filter_by(username="missing-user").first() is None


def test_us4_2_duplicate_username_shows_distinct_error_and_keeps_list(app, auth_client):
    """US4.2 an existing member gets a different error and is not added twice."""
    pid = project_id(app)
    before = membership_count(app, pid)
    owner = auth_client("alex")

    response = owner.post(
        f"/projects/{pid}/members",
        data={"username": "sam"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"&#34;sam&#34; is already a member of this project" in response.data
    assert membership_count(app, pid) == before


def test_us4_3_owner_removes_member_and_dashboard_hides_project(app, auth_client):
    """US4.3 removing a member updates the list and the user's dashboard."""
    pid = project_id(app)
    sam_id = user_id(app, "sam")
    owner = auth_client("alex")

    response = owner.post(
        f"/projects/{pid}/members/{sam_id}/remove",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b'data-username="sam"' not in response.data
    with app.app_context():
        assert (
            ProjectMember.query.filter_by(project_id=pid, user_id=sam_id).first()
            is None
        )

    dashboard = auth_client("sam").get("/")
    assert dashboard.status_code == 200
    assert b"TaskBoard Core" not in dashboard.data
    assert b"You have no projects yet" in dashboard.data


def test_us4_3_owner_can_remove_member_with_csrf_enabled(app, auth_client):
    """US4.3 the remove form carries a csrf token when protection is enabled."""
    pid = project_id(app)
    sam_id = user_id(app, "sam")
    app.config["WTF_CSRF_ENABLED"] = True
    owner = auth_client("alex")

    page = owner.get(f"/projects/{pid}/members")
    assert page.status_code == 200
    token = remove_form_csrf_token(page.get_data(as_text=True))

    response = owner.post(
        f"/projects/{pid}/members/{sam_id}/remove",
        data={"csrf_token": token},
        follow_redirects=True,
    )

    assert response.status_code == 200
    with app.app_context():
        assert (
            ProjectMember.query.filter_by(project_id=pid, user_id=sam_id).first()
            is None
        )


def test_us4_4_member_cannot_add_another_member(app, auth_client):
    """US4.4 a regular member's add request is forbidden and changes nothing."""
    pid = project_id(app)
    jordan_id = user_id(app, "jordan")
    before = membership_count(app, pid)
    member = auth_client("sam")

    response = member.post(
        f"/projects/{pid}/members",
        data={"username": "jordan"},
    )

    assert response.status_code == 403
    assert membership_count(app, pid) == before
    with app.app_context():
        assert (
            ProjectMember.query.filter_by(
                project_id=pid, user_id=jordan_id
            ).first()
            is None
        )


def test_us4_4_member_cannot_remove_another_member(app, auth_client):
    """US4.4 a regular member's remove request is forbidden and changes nothing."""
    pid = project_id(app)
    owner_id = user_id(app, "alex")
    before = membership_count(app, pid)
    member = auth_client("sam")

    response = member.post(f"/projects/{pid}/members/{owner_id}/remove")

    assert response.status_code == 403
    assert membership_count(app, pid) == before
    with app.app_context():
        assert (
            ProjectMember.query.filter_by(
                project_id=pid, user_id=owner_id
            ).one()
            is not None
        )


def test_us4_4_member_service_enforces_owner_only_access(app):
    """US4.4 the service also refuses add and remove for a non-owner member."""
    with app.app_context():
        project = Project.query.filter_by(key="WEB").one()
        member = User.query.filter_by(username="sam").one()
        owner = User.query.filter_by(username="alex").one()

        with pytest.raises(ForbiddenError):
            MemberService.add_member(member, project.id, "jordan")
        with pytest.raises(ForbiddenError):
            MemberService.remove_member(member, project.id, owner.id)


def test_us4_3_removing_a_non_member_is_not_found(app, auth_client):
    """US4.3 removing a user who is not in the project is a 404 and changes nothing."""
    pid = project_id(app)
    jordan_id = user_id(app, "jordan")
    before = membership_count(app, pid)

    response = auth_client("alex").post(f"/projects/{pid}/members/{jordan_id}/remove")

    assert response.status_code == 404
    assert membership_count(app, pid) == before


def test_us4_3_owner_cannot_be_removed(app, auth_client):
    """US4.3 the owner's own membership cannot be removed, so the project keeps an owner."""
    pid = project_id(app)
    alex_id = user_id(app, "alex")
    before = membership_count(app, pid)

    response = auth_client("alex").post(
        f"/projects/{pid}/members/{alex_id}/remove", follow_redirects=True
    )

    assert b"The project owner cannot be removed" in response.data
    assert membership_count(app, pid) == before
