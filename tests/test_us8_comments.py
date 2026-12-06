"""Exercise US8 through the issue comments page.

Authors: Elijah Damian-Ortiz
"""

import re

import pytest

from app.models import Comment, Issue


@pytest.fixture()
def discussion(app):
    """Locate the seeded issue without relying on fixed database IDs."""
    with app.app_context():
        issue = Issue.query.order_by(Issue.id).first()
        return f"/projects/{issue.project_id}/issues/{issue.id}/comments"


def test_us8_1_member_posts_with_name_and_time(auth_client, discussion):
    member = auth_client("sam")
    response = member.post(discussion, data={"body": "  Ready to review  "})
    assert response.status_code == 302
    html = member.get(response.location).get_data(as_text=True)
    entry = html.split('<li class="card">')[1].split("</li>")[0]
    assert "<strong>sam</strong>" in entry
    assert re.search(r'<time datetime="\d{4}-\d{2}-\d{2}T', entry)
    assert ">Ready to review</p>" in entry


def test_us8_2_newest_first(auth_client, discussion):
    member = auth_client("sam")
    for body in ("First update", "Second update"):
        assert member.post(discussion, data={"body": body}).status_code == 302
    html = member.get(discussion).get_data(as_text=True)
    assert html.index("Second update") < html.index("First update")


@pytest.mark.parametrize("body", ["", "   "])
def test_us8_3_blank_rejected(app, auth_client, discussion, body):
    member = auth_client("sam")
    with app.app_context():
        before = Comment.query.count()
    response = member.post(discussion, data={"body": body})
    assert response.status_code == 400
    assert b"Enter a comment" in response.data
    with app.app_context():
        assert Comment.query.count() == before


def test_us8_access(client, auth_client, discussion):
    assert client.get(discussion).status_code == 302
    outsider = auth_client("jordan")
    assert outsider.get(discussion).status_code == 403
    assert outsider.post(discussion, data={"body": "hello"}).status_code == 403
    missing = discussion.rsplit("/issues/", 1)[0] + "/issues/999999/comments"
    assert auth_client("sam").get(missing).status_code == 404
