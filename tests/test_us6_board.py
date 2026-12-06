"""
tests for US6 board view with status changes, one per acceptance criterion plus access rules.

Authors: Juan De La Garza
"""

from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import ROLE_OWNER, Issue, Project, ProjectMember, Sprint, User
from app.services.board_service import BoardService
from app.services.errors import ForbiddenError, ValidationError


def web_project_id(app) -> int:
    """return the seeded WEB project's id."""
    with app.app_context():
        return Project.query.filter_by(key="WEB").one().id


def issue_by_number(number: int) -> Issue:
    """return seeded issue WEB-<number>; call inside an app context."""
    return Issue.query.filter_by(issue_number=number).one()


def column_html(page: str, status: str) -> str:
    """return the html of one board column, so a test can check what is inside it."""
    marker = f'id="column-{status.lower().replace(" ", "-")}"'
    start = page.index(marker)
    end = page.find("</section>", start)
    return page[start:end]


def test_us6_1_board_groups_issues_by_status_with_card_details(app, auth_client):
    """each issue shows in its status column with key, title, assignee and points."""
    client = auth_client("sam")
    page = client.get(f"/projects/{web_project_id(app)}/board").get_data(as_text=True)
    with app.app_context():
        todo, progress, done = issue_by_number(1), issue_by_number(2), issue_by_number(3)
        expected = [(todo, "To Do"), (progress, "In Progress"), (done, "Done")]
        for issue, status in expected:
            column = column_html(page, status)
            assert f'id="issue-{issue.id}"' in column
            assert issue.issue_key in column and issue.title in column
            assignee = issue.assignee.username if issue.assignee else "Unassigned"
            assert assignee in column
            points = issue.story_points if issue.story_points is not None else "-"
            assert f"{points} pts" in column
        assert f'id="issue-{todo.id}"' not in column_html(page, "Done")


def test_us6_2_active_sprint_filters_board_and_sets_heading(app, auth_client):
    """with an active sprint, only its issues show and its name is the heading."""
    pid = web_project_id(app)
    with app.app_context():
        sprint = Sprint.query.filter_by(name="Sprint 1").one()
        sprint.status = "Active"  # set directly so the case does not depend on US7's route
        db.session.commit()
        in_sprint = [i.id for i in Issue.query.filter_by(sprint_id=sprint.id)]
        outside = [i.id for i in Issue.query.filter(Issue.sprint_id.is_(None))]
    page = auth_client("sam").get(f"/projects/{pid}/board").get_data(as_text=True)
    assert '<h1 id="board-heading">Sprint 1' in page
    for issue_id in in_sprint:
        assert f'id="issue-{issue_id}"' in page
    for issue_id in outside:
        assert f'id="issue-{issue_id}"' not in page


def test_us6_3_status_change_moves_card_and_persists(app, auth_client):
    """changing a status moves the card, and it stays there after a refresh."""
    client = auth_client("sam")
    pid = web_project_id(app)
    with app.app_context():
        issue_id = issue_by_number(1).id
    response = client.post(
        f"/projects/{pid}/board/issues/{issue_id}/status", data={"status": "In Progress"}
    )
    assert response.status_code == 302
    for _ in range(2):  # the second load is the refresh
        page = client.get(f"/projects/{pid}/board").get_data(as_text=True)
        assert f'id="issue-{issue_id}"' in column_html(page, "In Progress")
        assert f'id="issue-{issue_id}"' not in column_html(page, "To Do")
        assert page.count(f'id="issue-{issue_id}"') == 1
    with app.app_context():
        assert db.session.get(Issue, issue_id).status == "In Progress"


def test_us6_4_empty_board_shows_message(app, auth_client):
    """a project with no issues shows "No issues to show" and no cards."""
    with app.app_context():
        owner = User.query.filter_by(username="alex").one()
        empty = Project(name="Empty project", key="EMPTY")
        db.session.add(empty)
        db.session.flush()
        db.session.add(ProjectMember(project_id=empty.id, user_id=owner.id, role=ROLE_OWNER))
        db.session.commit()
        empty_id = empty.id
    response = auth_client("alex").get(f"/projects/{empty_id}/board")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "No issues to show" in page
    assert 'class="card issue-card"' not in page


def test_us6_4_active_sprint_with_no_issues_shows_message(app, auth_client):
    """an active sprint with nothing in it also shows the empty message."""
    pid = web_project_id(app)
    with app.app_context():
        today = date.today()
        db.session.add(
            Sprint(
                project_id=pid,
                name="Empty sprint",
                status="Active",
                start_date=today,
                end_date=today + timedelta(days=7),
            )
        )
        db.session.commit()
    page = auth_client("alex").get(f"/projects/{pid}/board").get_data(as_text=True)
    assert "No issues to show" in page
    assert '<h1 id="board-heading">Empty sprint' in page


def test_us6_owner_can_use_board(app, auth_client):
    """the owner is a member too, so the board opens for them."""
    response = auth_client("alex").get(f"/projects/{web_project_id(app)}/board")
    assert response.status_code == 200


@pytest.mark.parametrize("method", ["get", "post"])
def test_us6_non_member_is_denied(app, auth_client, method):
    """someone outside the project gets 403 on the board and on status changes."""
    pid = web_project_id(app)
    with app.app_context():
        issue_id = issue_by_number(1).id
    url = (
        f"/projects/{pid}/board"
        if method == "get"
        else f"/projects/{pid}/board/issues/{issue_id}/status"
    )
    response = getattr(auth_client("jordan"), method)(url, data={"status": "Done"})
    assert response.status_code == 403
    with app.app_context():
        assert db.session.get(Issue, issue_id).status == "To Do"


def test_us6_unknown_status_is_refused(app):
    """the service refuses a status that is not one of the three columns."""
    pid = web_project_id(app)
    with app.app_context():
        member = User.query.filter_by(username="sam").one()
        with pytest.raises(ValidationError):
            BoardService(pid, member.id).change_status(issue_by_number(1).id, "Blocked")


def test_us6_service_refuses_non_member(app):
    """the service itself refuses a non-member, not just the route decorator."""
    pid = web_project_id(app)
    with app.app_context():
        outsider = User.query.filter_by(username="jordan").one()
        with pytest.raises(ForbiddenError):
            BoardService(pid, outsider.id).board()
