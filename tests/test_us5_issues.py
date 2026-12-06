"""
tests for US5 create and edit issues in the backlog: one test per acceptance criterion,
plus service unit tests and access rules.

Authors: Aden Lytle
"""

import pytest

from app.extensions import db
from app.models import ROLE_OWNER, Comment, Issue, Project, ProjectMember, Sprint, User
from app.services.errors import ForbiddenError, NotFoundError
from app.services.issue_service import IssueDraft, IssueFieldError, IssueService


def project_id(app) -> int:
    """return the seeded WEB project's id."""
    with app.app_context():
        return Project.query.filter_by(key="WEB").one().id


def user_id(app, username: str) -> int:
    """return a seeded user's id by username."""
    with app.app_context():
        return User.query.filter_by(username=username).one().id


def issue_id(app, number: int) -> int:
    """return the id of seeded issue WEB-<number>."""
    with app.app_context():
        return Issue.query.filter_by(issue_number=number).one().id


def issue_count(app) -> int:
    """return how many issues exist in every project."""
    with app.app_context():
        return Issue.query.count()


def issue_form(**overrides) -> dict:
    """return a valid issue form post, with any field overridden."""
    data = {
        "title": "Add password reset",
        "description": "Email a reset link",
        "issue_type": "story",
        "priority": "high",
        "story_points": "5",
        "assignee_id": "0",
    }
    data.update(overrides)
    return data


def backlog_row(page: str, row_id: int) -> str:
    """return the html of one backlog row, so a test can check what is in it."""
    start = page.index(f'id="issue-{row_id}"')
    return page[start:page.index("</tr>", start)]


# US5.1 - create an issue


def test_us5_1_member_creates_issue_with_key_and_to_do_status(app, auth_client):
    """a member's new issue is on the backlog as WEB-<next number> with status To Do."""
    client = auth_client("sam")
    pid = project_id(app)
    sam = user_id(app, "sam")
    response = client.post(
        f"/projects/{pid}/issues/new", data=issue_form(assignee_id=str(sam))
    )
    assert response.status_code == 302
    with app.app_context():
        issue = Issue.query.filter_by(title="Add password reset").one()
        assert issue.issue_key == "WEB-5"  # the seed used numbers 1-4
        assert issue.status == "To Do" and issue.sprint_id is None
        new_id = issue.id
    page = client.get(f"/projects/{pid}/backlog").get_data(as_text=True)
    row = backlog_row(page, new_id)
    for text in ("WEB-5", "Add password reset", "story", "high", "To Do", ">5<", "sam"):
        assert text in row


def test_us5_1_optional_fields_may_be_left_blank(app, auth_client):
    """description, story points and assignee are optional."""
    client = auth_client("alex")
    pid = project_id(app)
    data = issue_form(description="", story_points="", assignee_id="0")
    assert client.post(f"/projects/{pid}/issues/new", data=data).status_code == 302
    with app.app_context():
        issue = Issue.query.filter_by(title="Add password reset").one()
        assert issue.story_points is None and issue.assignee_id is None
        assert issue.description == ""


def test_us5_1_issue_numbers_never_repeat(app):
    """a deleted issue's number is not reused; each new issue takes the next one."""
    pid = project_id(app)
    with app.app_context():
        service = IssueService(pid, user_id(app, "sam"))
        first = service.create_issue(IssueDraft("First", "task", "low"))
        service.delete_issue(first.id)
        second = service.create_issue(IssueDraft("Second", "bug", "medium"))
        assert first.issue_number == 5
        assert second.issue_key == "WEB-6"


# US5.2 - invalid title or story points


def test_us5_2_empty_title_shows_error_and_creates_nothing(app, auth_client):
    """an empty title is refused with the error beside the title field."""
    client = auth_client("sam")
    before = issue_count(app)
    response = client.post(
        f"/projects/{project_id(app)}/issues/new", data=issue_form(title="   ")
    )
    assert response.status_code == 400
    page = response.get_data(as_text=True)
    assert 'id="issue-title-error">title is required' in page
    assert issue_count(app) == before


@pytest.mark.parametrize("points", ["4", "0", "21", "abc"])
def test_us5_2_story_points_outside_the_scale_are_refused(app, auth_client, points):
    """story points not one of 1, 2, 3, 5, 8, 13 are refused beside the points field."""
    client = auth_client("sam")
    before = issue_count(app)
    response = client.post(
        f"/projects/{project_id(app)}/issues/new", data=issue_form(story_points=points)
    )
    assert response.status_code == 400
    page = response.get_data(as_text=True)
    assert 'id="issue-points-error">story points must be one of 1, 2, 3, 5, 8, 13' in page
    assert issue_count(app) == before


@pytest.mark.parametrize("points", ["1", "13"])
def test_us5_2_story_points_at_the_scale_ends_are_accepted(app, auth_client, points):
    """the smallest and largest allowed story points are accepted."""
    client = auth_client("sam")
    response = client.post(
        f"/projects/{project_id(app)}/issues/new", data=issue_form(story_points=points)
    )
    assert response.status_code == 302
    with app.app_context():
        assert Issue.query.filter_by(title="Add password reset").one().story_points == int(points)


def test_us5_2_service_refuses_bad_points_and_empty_title(app):
    """the service enforces the same rules without the form."""
    pid = project_id(app)
    with app.app_context():
        service = IssueService(pid, user_id(app, "sam"))
        with pytest.raises(IssueFieldError) as err:
            service.create_issue(IssueDraft("Bad points", "task", "low", story_points=4))
        assert err.value.field == "story_points"
        with pytest.raises(IssueFieldError) as err:
            service.create_issue(IssueDraft("", "task", "low"))
        assert err.value.field == "title"
        assert Issue.query.count() == 4


# US5.3 - edit an issue


def test_us5_3_member_edits_issue_and_backlog_shows_new_values(app, auth_client):
    """every editable field changes and the backlog row shows the new values."""
    client = auth_client("sam")
    pid = project_id(app)
    target = issue_id(app, 4)
    alex = user_id(app, "alex")
    data = issue_form(
        title="Export burndown as csv",
        description="Changed",
        issue_type="bug",
        priority="low",
        story_points="8",
        assignee_id=str(alex),
    )
    response = client.post(f"/projects/{pid}/issues/{target}/edit", data=data)
    assert response.status_code == 302
    row = backlog_row(client.get(f"/projects/{pid}/backlog").get_data(as_text=True), target)
    for text in ("WEB-4", "Export burndown as csv", "bug", "low", ">8<", "alex"):
        assert text in row
    with app.app_context():
        assert db.session.get(Issue, target).description == "Changed"


def test_us5_3_edit_form_shows_current_values(app, auth_client):
    """the edit page opens filled with the issue's current values."""
    client = auth_client("sam")
    target = issue_id(app, 3)
    page = client.get(f"/projects/{project_id(app)}/issues/{target}/edit").get_data(as_text=True)
    assert 'value="Set up repository guidelines"' in page
    assert '<option selected value="bug">' in page
    assert '<option selected value="2">' in page


def test_us5_3_invalid_edit_keeps_old_values(app, auth_client):
    """an edit with an empty title is refused and the issue is unchanged."""
    client = auth_client("sam")
    target = issue_id(app, 3)
    response = client.post(
        f"/projects/{project_id(app)}/issues/{target}/edit", data=issue_form(title="")
    )
    assert response.status_code == 400
    with app.app_context():
        assert db.session.get(Issue, target).title == "Set up repository guidelines"


# US5.4 - delete an issue


def test_us5_4_delete_asks_for_confirmation_first(app, auth_client):
    """opening delete shows a confirmation and deletes nothing yet."""
    client = auth_client("sam")
    target = issue_id(app, 3)
    page = client.get(f"/projects/{project_id(app)}/issues/{target}/delete").get_data(
        as_text=True
    )
    assert 'id="confirm-delete"' in page and "WEB-3" in page
    with app.app_context():
        assert db.session.get(Issue, target) is not None


def test_us5_4_confirmed_delete_removes_issue_from_project(app, auth_client):
    """after confirming, the issue and its comments no longer exist in the project."""
    client = auth_client("sam")
    pid = project_id(app)
    target = issue_id(app, 2)  # the seeded issue with a comment
    response = client.post(f"/projects/{pid}/issues/{target}/delete")
    assert response.status_code == 302
    with app.app_context():
        assert db.session.get(Issue, target) is None
        assert Comment.query.filter_by(issue_id=target).count() == 0
    assert client.get(f"/projects/{pid}/issues/{target}/edit").status_code == 404


# US5.5 - assignee list holds members only


def test_us5_5_assignee_list_offers_only_project_members(app, auth_client):
    """the assignee options are the project's members, never a non-member."""
    client = auth_client("sam")
    page = client.get(f"/projects/{project_id(app)}/issues/new").get_data(as_text=True)
    select = page[page.index('id="issue-assignee"'):]
    select = select[:select.index("</select>")]
    assert f'value="{user_id(app, "alex")}"' in select
    assert f'value="{user_id(app, "sam")}"' in select
    assert f'value="{user_id(app, "jordan")}"' not in select
    assert "jordan" not in select


def test_us5_5_non_member_assignee_is_refused(app, auth_client):
    """posting a non-member as assignee is refused and creates nothing."""
    client = auth_client("sam")
    before = issue_count(app)
    data = issue_form(assignee_id=str(user_id(app, "jordan")))
    response = client.post(f"/projects/{project_id(app)}/issues/new", data=data)
    assert response.status_code == 400
    assert issue_count(app) == before


def test_us5_5_service_refuses_non_member_assignee(app):
    """the service rejects a non-member assignee even without the form."""
    pid = project_id(app)
    with app.app_context():
        service = IssueService(pid, user_id(app, "sam"))
        draft = IssueDraft("Task", "task", "low", assignee_id=user_id(app, "jordan"))
        with pytest.raises(IssueFieldError, match="member of the project"):
            service.create_issue(draft)
        names = [user.username for user in service.list_assignees()]
        assert names == ["alex", "sam"]


# US5.6 - the backlog shows only issues with no sprint


def test_us5_6_issues_in_a_sprint_are_not_on_the_backlog(app, auth_client):
    """issues in a sprint are hidden; issues with no sprint are listed."""
    client = auth_client("sam")
    page = client.get(f"/projects/{project_id(app)}/backlog").get_data(as_text=True)
    with app.app_context():
        for number in (1, 2):  # seeded into Sprint 1
            assert Issue.query.filter_by(issue_number=number).one().title not in page
        for number in (3, 4):  # seeded with no sprint
            assert f"WEB-{number}" in page


def test_us5_6_issue_moved_into_a_sprint_leaves_the_backlog(app, auth_client):
    """putting a backlog issue into a sprint takes it off the backlog page."""
    client = auth_client("sam")
    pid = project_id(app)
    with app.app_context():
        sprint = Sprint.query.filter_by(name="Sprint 1").one()
        Issue.query.filter_by(issue_number=4).one().sprint_id = sprint.id
        db.session.commit()
    page = client.get(f"/projects/{pid}/backlog").get_data(as_text=True)
    assert "WEB-4" not in page and "WEB-3" in page


# access rules


def test_us5_non_member_is_denied_every_issue_page(app, auth_client):
    """a non-member editing the url gets 403 and changes nothing."""
    client = auth_client("jordan")
    pid = project_id(app)
    target = issue_id(app, 3)
    assert client.get(f"/projects/{pid}/backlog").status_code == 403
    assert client.get(f"/projects/{pid}/issues/new").status_code == 403
    assert client.post(f"/projects/{pid}/issues/new", data=issue_form()).status_code == 403
    issue_url = f"/projects/{pid}/issues/{target}"
    assert client.post(f"{issue_url}/edit", data=issue_form()).status_code == 403
    assert client.post(f"{issue_url}/delete").status_code == 403
    with app.app_context():
        assert db.session.get(Issue, target).title == "Set up repository guidelines"


def test_us5_signed_out_user_is_sent_to_login(app, client):
    """the backlog needs a signed-in user."""
    response = client.get(f"/projects/{project_id(app)}/backlog")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_us5_issue_from_another_project_is_not_found(app, auth_client):
    """an issue id from another project gives 404, even to a member of both."""
    with app.app_context():
        other = Project(name="Other", key="OTH")
        db.session.add(other)
        db.session.flush()
        alex = User.query.filter_by(username="alex").one()
        db.session.add(ProjectMember(project_id=other.id, user_id=alex.id, role=ROLE_OWNER))
        db.session.commit()
        other_id = other.id
    client = auth_client("alex")
    target = issue_id(app, 3)
    assert client.get(f"/projects/{other_id}/issues/{target}/edit").status_code == 404
    assert client.post(f"/projects/{other_id}/issues/{target}/delete").status_code == 404
    with app.app_context():
        assert db.session.get(Issue, target) is not None


def test_us5_service_refuses_non_member(app):
    """the service itself refuses a user who is not in the project."""
    pid = project_id(app)
    with app.app_context():
        service = IssueService(pid, user_id(app, "jordan"))
        with pytest.raises(ForbiddenError):
            service.list_backlog()
        with pytest.raises(ForbiddenError):
            service.create_issue(IssueDraft("Sneaky", "task", "low"))


def test_us5_service_missing_issue_is_not_found(app):
    """editing an issue id that does not exist raises NotFoundError."""
    pid = project_id(app)
    with app.app_context():
        service = IssueService(pid, user_id(app, "sam"))
        with pytest.raises(NotFoundError):
            service.update_issue(999999, IssueDraft("Nope", "task", "low"))
