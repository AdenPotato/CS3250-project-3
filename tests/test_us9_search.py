"""
tests for US9 search issues: one or more tests per acceptance criterion, plus service
unit tests and access rules.

Authors: Aden Lytle
"""

import re

import pytest

from app.extensions import db
from app.models import ROLE_OWNER, Issue, Project, ProjectMember, User
from app.services.errors import ForbiddenError, ValidationError
from app.services.search_service import SearchFilters, SearchService

NO_MATCHES = "No issues match these filters"

# the seed: WEB-1 sprint/To Do/story/high/alex, WEB-2 sprint/In Progress/task/medium/sam,
# WEB-3 backlog/Done/bug/low/alex, WEB-4 backlog/To Do/story/medium/unassigned


def project_id(app) -> int:
    """return the seeded WEB project's id."""
    with app.app_context():
        return Project.query.filter_by(key="WEB").one().id


def user_id(app, username: str) -> int:
    """return a seeded user's id by username."""
    with app.app_context():
        return User.query.filter_by(username=username).one().id


def search(client, pid: int, **filters):
    """run a search as the given client and return the response."""
    return client.get(f"/projects/{pid}/search", query_string=filters)


def result_keys(response) -> list:
    """return the issue keys listed in a search results page, in order."""
    return re.findall(r'class="issue-key">([A-Z]+-\d+)<', response.get_data(as_text=True))


def service_keys(app, username: str, filters: SearchFilters) -> list:
    """run the search service directly as a seeded user and return the issue keys."""
    with app.app_context():
        service = SearchService(project_id(app), user_id(app, username))
        return [issue.issue_key for issue in service.search(filters)]


# US9.1 - filter by assignee, type, priority or status, from the backlog and every sprint


def test_us9_1_filter_by_assignee_spans_backlog_and_sprint(app, auth_client):
    """alex's issues are WEB-1 in the sprint and WEB-3 in the backlog, and only those."""
    client = auth_client("sam")
    response = search(client, project_id(app), assignee_id=user_id(app, "alex"))
    assert response.status_code == 200
    assert result_keys(response) == ["WEB-1", "WEB-3"]
    page = response.get_data(as_text=True)
    assert "Sprint 1" in page and "Backlog" in page


def test_us9_1_filter_by_unassigned(app, auth_client):
    """the unassigned choice lists only the issue with no assignee."""
    client = auth_client("sam")
    response = search(client, project_id(app), assignee_id="0")
    assert result_keys(response) == ["WEB-4"]


@pytest.mark.parametrize(
    "field, value, expected",
    [
        ("issue_type", "story", ["WEB-1", "WEB-4"]),
        ("issue_type", "bug", ["WEB-3"]),
        ("priority", "medium", ["WEB-2", "WEB-4"]),
        ("priority", "high", ["WEB-1"]),
        ("status", "To Do", ["WEB-1", "WEB-4"]),
        ("status", "In Progress", ["WEB-2"]),
        ("status", "Done", ["WEB-3"]),
    ],
)
def test_us9_1_filter_by_one_field(app, auth_client, field, value, expected):
    """a single type, priority or status filter shows only the matching issues."""
    client = auth_client("alex")
    response = search(client, project_id(app), **{field: value})
    assert response.status_code == 200
    assert result_keys(response) == expected


def test_us9_1_no_filter_lists_every_issue(app, auth_client):
    """opening the search page with no filters lists every issue of the project."""
    client = auth_client("alex")
    response = search(client, project_id(app))
    assert result_keys(response) == ["WEB-1", "WEB-2", "WEB-3", "WEB-4"]


def test_us9_1_service_filters_one_field(app):
    """the service alone applies a single filter, with no flask request."""
    assert service_keys(app, "alex", SearchFilters(priority="low")) == ["WEB-3"]
    sam = user_id(app, "sam")
    assert service_keys(app, "alex", SearchFilters(assignee_id=sam)) == ["WEB-2"]


# US9.2 - combined filters must all match


def test_us9_2_combined_filters_all_match(app, auth_client):
    """story and medium together leave only WEB-4, though each alone matches two."""
    client = auth_client("sam")
    response = search(client, project_id(app), issue_type="story", priority="medium")
    assert response.status_code == 200
    assert result_keys(response) == ["WEB-4"]


def test_us9_2_assignee_and_status_combined(app, auth_client):
    """alex and To Do together leave only WEB-1, not alex's Done issue or WEB-4."""
    client = auth_client("sam")
    response = search(
        client, project_id(app), assignee_id=user_id(app, "alex"), status="To Do"
    )
    assert result_keys(response) == ["WEB-1"]


def test_us9_2_service_combines_every_filter(app):
    """all four filters together match the one issue that has every value."""
    filters = SearchFilters(
        assignee_id=user_id(app, "sam"), issue_type="task", priority="medium",
        status="In Progress",
    )
    assert service_keys(app, "sam", filters) == ["WEB-2"]
    filters.priority = "high"
    assert service_keys(app, "sam", filters) == []


# US9.3 - no matches


def test_us9_3_no_matches_shows_message(app, auth_client):
    """a bug that is To Do does not exist, so the page says no issues match."""
    client = auth_client("alex")
    response = search(client, project_id(app), issue_type="bug", status="To Do")
    assert response.status_code == 200
    assert result_keys(response) == []
    assert NO_MATCHES in response.get_data(as_text=True)


def test_us9_3_message_absent_when_issues_match(app, auth_client):
    """the no-match message is not shown while there are results."""
    client = auth_client("alex")
    response = search(client, project_id(app), issue_type="bug")
    assert NO_MATCHES not in response.get_data(as_text=True)


# access, scoping and invalid filters


def test_us9_non_member_gets_403(app, auth_client):
    """a signed-in user who is not a member cannot open the project's search page."""
    client = auth_client("jordan")
    assert search(client, project_id(app)).status_code == 403


def test_us9_signed_out_is_sent_to_login(app, client):
    """a visitor who is not signed in is redirected to log in."""
    response = search(client, project_id(app))
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_us9_service_refuses_non_member(app):
    """the service itself refuses a user who is not a member of the project."""
    with app.app_context():
        service = SearchService(project_id(app), user_id(app, "jordan"))
        with pytest.raises(ForbiddenError):
            service.search(SearchFilters())


def test_us9_results_are_scoped_to_the_project(app, auth_client):
    """an issue in another project never appears in this project's results."""
    with app.app_context():
        alex = User.query.filter_by(username="alex").one()
        other = Project(name="Other", key="OTH")
        db.session.add(other)
        db.session.flush()
        db.session.add(ProjectMember(project_id=other.id, user_id=alex.id, role=ROLE_OWNER))
        db.session.add(Issue(
            project_id=other.id, issue_number=other.allocate_issue_number(),
            title="Other story", issue_type="story", priority="medium", status="To Do",
        ))
        db.session.commit()
    client = auth_client("alex")
    response = search(client, project_id(app), issue_type="story")
    assert result_keys(response) == ["WEB-1", "WEB-4"]


def test_us9_assignee_outside_project_is_refused(app, auth_client):
    """filtering by a user who is not a member is refused with a message."""
    client = auth_client("alex")
    response = search(client, project_id(app), assignee_id=user_id(app, "jordan"))
    assert response.status_code == 400
    page = response.get_data(as_text=True)
    assert "assignee must be a member of the project" in page
    assert NO_MATCHES not in page


@pytest.mark.parametrize(
    "filters", [{"issue_type": "epic"}, {"status": "Blocked"}, {"assignee_id": "abc"}]
)
def test_us9_invalid_filter_value_is_refused(app, auth_client, filters):
    """a value that is not one of the choices is refused, not searched for."""
    client = auth_client("alex")
    response = search(client, project_id(app), **filters)
    assert response.status_code == 400
    assert result_keys(response) == []


@pytest.mark.parametrize(
    "filters",
    [SearchFilters(issue_type="epic"), SearchFilters(priority="urgent"),
     SearchFilters(unassigned=True, assignee_id=1)],
)
def test_us9_service_rejects_invalid_filters(app, filters):
    """the service refuses values outside the allowed sets and contradictory assignees."""
    with app.app_context():
        service = SearchService(project_id(app), user_id(app, "alex"))
        with pytest.raises(ValidationError):
            service.search(filters)
