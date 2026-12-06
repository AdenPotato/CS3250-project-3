"""
tests for US7 plan sprints: one test per acceptance criterion, plus service unit tests.

Authors: Juan De La Garza
"""

from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import Issue, Project, Sprint, User
from app.services.errors import ForbiddenError, ValidationError
from app.services.sprint_service import SprintService, total_points

TODAY = date.today()


def project_id(app) -> int:
    """return the seeded WEB project's id."""
    with app.app_context():
        return Project.query.filter_by(key="WEB").one().id


def user_id(app, username: str) -> int:
    """return a seeded user's id by username."""
    with app.app_context():
        return User.query.filter_by(username=username).one().id


def seeded_sprint_id(app) -> int:
    """return the id of the seeded planned sprint, Sprint 1."""
    with app.app_context():
        return Sprint.query.filter_by(name="Sprint 1").one().id


def issue_id(app, number: int) -> int:
    """return the id of seeded issue WEB-<number>."""
    with app.app_context():
        return Issue.query.filter_by(issue_number=number).one().id


def create_sprint(client, pid, name="Sprint 2", start=TODAY, days=14):
    """post the create sprint form."""
    return client.post(
        f"/projects/{pid}/sprints",
        data={
            "name": name,
            "start_date": start.isoformat(),
            "end_date": (start + timedelta(days=days)).isoformat(),
        },
    )


# US7.1 - create a sprint


def test_us7_1_owner_creates_planned_sprint(app, auth_client):
    """a sprint with a name and an end date after the start is listed as Planned."""
    client = auth_client("alex")
    pid = project_id(app)
    response = create_sprint(client, pid, name="Sprint 2")
    assert response.status_code == 302
    page = client.get(f"/projects/{pid}/sprints").get_data(as_text=True)
    assert "Sprint 2" in page
    with app.app_context():
        assert Sprint.query.filter_by(name="Sprint 2").one().status == "Planned"


@pytest.mark.parametrize("days", [0, -3])
def test_us7_1_end_date_must_follow_start(app, auth_client, days):
    """an end date on or before the start date is refused with a message."""
    client = auth_client("alex")
    pid = project_id(app)
    response = create_sprint(client, pid, name="Backwards", days=days)
    assert response.status_code == 400
    assert "end date must be after start date" in response.get_data(as_text=True)
    with app.app_context():
        assert Sprint.query.filter_by(name="Backwards").first() is None


# US7.2 - fill a planned sprint


def test_us7_2_add_unsprinted_issues_shows_total_points(app, auth_client):
    """issues in no sprint join a planned sprint and its total points add up."""
    client = auth_client("alex")
    pid = project_id(app)
    sid = seeded_sprint_id(app)
    done_issue = issue_id(app, 3)
    response = client.post(
        f"/projects/{pid}/sprints/{sid}/issues", data={"issue_ids": [done_issue]}
    )
    assert response.status_code == 302
    page = client.get(f"/projects/{pid}/sprints").get_data(as_text=True)
    assert f'id="sprint-{sid}-issue-{done_issue}"' in page
    assert "Total story points: 10" in page  # seeded 5 + 3, plus WEB-3's 2


def test_us7_2_issue_already_in_sprint_is_refused(app):
    """an issue that is already in a sprint cannot be added again."""
    pid = project_id(app)
    with app.app_context():
        service = SprintService(pid, user_id(app, "alex"))
        sprint = service.create_sprint("Sprint 2", TODAY, TODAY + timedelta(days=7))
        with pytest.raises(ValidationError, match="already in a sprint"):
            service.add_issues(sprint.id, [issue_id(app, 1)])


# US7.3 - start a sprint


def test_us7_3_start_planned_sprint_becomes_active(app, auth_client):
    """starting a planned sprint while none is active makes it Active."""
    client = auth_client("alex")
    pid = project_id(app)
    sid = seeded_sprint_id(app)
    client.post(f"/projects/{pid}/sprints/{sid}/start")
    with app.app_context():
        assert db.session.get(Sprint, sid).status == "Active"


def test_black_box_us7_3_second_active_sprint_refused(app, auth_client):
    """black-box test: from the outside, a second start shows the refusal message."""
    client = auth_client("alex")
    pid = project_id(app)
    first = seeded_sprint_id(app)
    create_sprint(client, pid, name="Sprint 2")
    with app.app_context():
        second = Sprint.query.filter_by(name="Sprint 2").one().id
    client.post(f"/projects/{pid}/sprints/{first}/start")
    response = client.post(f"/projects/{pid}/sprints/{second}/start", follow_redirects=True)
    assert "another sprint is already active" in response.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(Sprint, second).status == "Planned"


# US7.4 - complete a sprint


def test_white_box_us7_4_complete_returns_unfinished_issues(app):
    """white-box test: completing walks the sprint's issues and unlinks every non-Done one."""
    pid = project_id(app)
    with app.app_context():
        service = SprintService(pid, user_id(app, "alex"))
        sprint = Sprint.query.filter_by(name="Sprint 1").one()
        in_progress = Issue.query.filter_by(issue_number=2).one()
        in_progress.status = "Done"
        db.session.commit()
        service.start_sprint(sprint.id)
        service.complete_sprint(sprint.id)
        assert sprint.status == "Completed"
        assert Issue.query.filter_by(issue_number=1).one().sprint_id is None  # To Do left
        assert Issue.query.filter_by(issue_number=2).one().sprint_id == sprint.id  # Done stays


def test_us7_4_complete_through_page(app, auth_client):
    """the complete button marks the sprint Completed and unfinished issues leave it."""
    client = auth_client("alex")
    pid = project_id(app)
    sid = seeded_sprint_id(app)
    client.post(f"/projects/{pid}/sprints/{sid}/start")
    client.post(f"/projects/{pid}/sprints/{sid}/complete")
    with app.app_context():
        assert db.session.get(Sprint, sid).status == "Completed"
        assert Issue.query.filter_by(sprint_id=sid).count() == 0  # both seeded issues unfinished


def test_us7_4_only_active_sprint_can_be_completed(app):
    """completing a sprint that was never started is refused."""
    pid = project_id(app)
    with app.app_context():
        service = SprintService(pid, user_id(app, "alex"))
        with pytest.raises(ValidationError, match="only an active sprint"):
            service.complete_sprint(seeded_sprint_id(app))


# US7.5 - members who are not the owner are denied


@pytest.mark.parametrize(
    "method, path",
    [
        ("get", "/projects/{pid}/sprints"),
        ("post", "/projects/{pid}/sprints"),
        ("post", "/projects/{pid}/sprints/{sid}/issues"),
        ("post", "/projects/{pid}/sprints/{sid}/start"),
        ("post", "/projects/{pid}/sprints/{sid}/complete"),
    ],
)
def test_us7_5_member_is_denied(app, auth_client, method, path):
    """a member who is not the owner gets 403 on every sprint action."""
    client = auth_client("sam")
    url = path.format(pid=project_id(app), sid=seeded_sprint_id(app))
    response = getattr(client, method)(url)
    assert response.status_code == 403
    with app.app_context():
        assert db.session.get(Sprint, seeded_sprint_id(app)).status == "Planned"


def test_us7_5_service_refuses_member(app):
    """the service itself refuses a member, not just the route decorator."""
    pid = project_id(app)
    with app.app_context():
        service = SprintService(pid, user_id(app, "sam"))
        with pytest.raises(ForbiddenError):
            service.create_sprint("Sneaky", TODAY, TODAY + timedelta(days=7))


def test_total_points_counts_unestimated_as_zero(app):
    """issues without story points add nothing to the sprint total."""
    with app.app_context():
        sprint = Sprint.query.filter_by(name="Sprint 1").one()
        assert total_points(sprint) == 8
        backlog = Issue.query.filter_by(issue_number=4).one()
        backlog.sprint_id = sprint.id
        db.session.commit()
        assert total_points(sprint) == 8
