"""
tests for US10 my work page: one test per acceptance criterion, plus service unit
tests and the sign-in and membership rules.

Authors: Aden Lytle
"""

from app.extensions import db
from app.models import ROLE_OWNER, Issue, Project, ProjectMember, User
from app.services.my_work_service import NOTHING_ASSIGNED, MyWorkService


def user_id(app, username: str) -> int:
    """return a seeded user's id by username."""
    with app.app_context():
        return User.query.filter_by(username=username).one().id


def add_project(app, owner: str, key: str, name: str) -> int:
    """create a second project owned by a seeded user and return its id."""
    with app.app_context():
        project = Project(name=name, key=key, description="")
        db.session.add(project)
        db.session.flush()
        owner_id = User.query.filter_by(username=owner).one().id
        db.session.add(ProjectMember(project_id=project.id, user_id=owner_id, role=ROLE_OWNER))
        db.session.commit()
        return project.id


def add_issue(app, project_id: int, assignee: str, title: str, **fields) -> None:
    """add an issue to a project, assigned to a seeded user."""
    with app.app_context():
        project = db.session.get(Project, project_id)
        db.session.add(
            Issue(
                project_id=project_id,
                assignee_id=User.query.filter_by(username=assignee).one().id,
                issue_number=project.allocate_issue_number(),
                title=title,
                issue_type=fields.get("issue_type", "task"),
                priority=fields.get("priority", "medium"),
                status=fields.get("status", "To Do"),
            )
        )
        db.session.commit()


def row_for(html: str, key: str) -> str:
    """return the table row holding an issue key, or an empty string."""
    for row in html.split("<tr"):
        if f">{key}<" in row:
            return row
    return ""


def test_us10_1_lists_assigned_issues_from_several_projects(app, auth_client):
    """alex sees open issues from WEB and a second project with every listed field."""
    api = add_project(app, "alex", "API", "Public API")
    add_issue(app, api, "alex", "Write rate limiter", priority="high", status="In Progress")

    html = auth_client("alex").get("/my-work").get_data(as_text=True)

    web_row = row_for(html, "WEB-1")
    assert "TaskBoard Core" in web_row
    assert "Define backlog workflow" in web_row
    assert "To Do" in web_row and "high" in web_row
    api_row = row_for(html, "API-1")
    assert "Public API" in api_row
    assert "Write rate limiter" in api_row
    assert "In Progress" in api_row and "high" in api_row


def test_us10_1_lists_only_my_issues(auth_client):
    """sam sees the issue assigned to sam and none of alex's or the unassigned ones."""
    html = auth_client("sam").get("/my-work").get_data(as_text=True)
    assert "WEB-2" in html
    assert "Build sprint board columns" in html
    for other_key in ("WEB-1", "WEB-3", "WEB-4"):
        assert other_key not in html


def test_us10_2_done_issue_not_listed(auth_client):
    """alex's seeded Done issue WEB-3 is left off while the To Do one is shown."""
    html = auth_client("alex").get("/my-work").get_data(as_text=True)
    assert "WEB-1" in html
    assert "WEB-3" not in html
    assert "Set up repository guidelines" not in html


def test_us10_3_nothing_assigned_message(auth_client):
    """jordan has no assigned issues and sees the empty message."""
    resp = auth_client("jordan").get("/my-work")
    assert resp.status_code == 200
    assert NOTHING_ASSIGNED in resp.get_data(as_text=True)
    assert 'id="my-work"' not in resp.get_data(as_text=True)


def test_us10_3_only_done_issues_shows_nothing_assigned(app, auth_client):
    """a user whose only assigned issue is Done also sees the empty message."""
    with app.app_context():
        issue = Issue.query.filter_by(issue_number=2).one()
        issue.status = "Done"
        db.session.commit()
    html = auth_client("sam").get("/my-work").get_data(as_text=True)
    assert NOTHING_ASSIGNED in html


def test_my_work_requires_login(client):
    """signed-out visitors are sent to the login page."""
    resp = client.get("/my-work")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_service_open_issues_excludes_done_and_orders_by_project(app):
    """the service returns alex's open issues, grouped by project key then number."""
    api = add_project(app, "alex", "API", "Public API")
    add_issue(app, api, "alex", "Write rate limiter")
    add_issue(app, api, "alex", "Ship v1", status="Done")
    alex = user_id(app, "alex")
    with app.app_context():
        keys = [issue.issue_key for issue in MyWorkService(alex).open_issues()]
    assert keys == ["API-1", "WEB-1"]


def test_service_skips_projects_the_user_left(app):
    """an issue still assigned to a user who is no longer a member is not shown."""
    sam = user_id(app, "sam")
    with app.app_context():
        ProjectMember.query.filter_by(user_id=sam).delete()
        db.session.commit()
        assert MyWorkService(sam).open_issues() == []
