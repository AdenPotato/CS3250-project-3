"""
tests for US2 log in and out: one or more tests per acceptance criterion, plus service unit tests.

Authors: Aden Lytle
"""

import pytest

from app.services.auth_service import AuthService, InvalidCredentialsError

PASSWORD = "Password123!"
ERROR_TEXT = b"invalid username or password"


def log_in(client, username="alex", password=PASSWORD):
    """post the login form without following the redirect."""
    return client.post("/login", data={"username": username, "password": password})


def is_logged_in(client) -> bool:
    """report whether the client's session reaches the dashboard."""
    return client.get("/").status_code == 200


# US2.1 - correct credentials land on the dashboard


def test_us2_1_correct_login_lands_on_dashboard(client):
    """the right username and password redirect to the projects dashboard."""
    resp = log_in(client)
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/")
    page = client.get("/")
    assert page.status_code == 200
    assert b"Website Redesign" in page.data or b"WEB" in page.data


def test_us2_1_service_returns_matching_user(app):
    """the service returns the user whose password matches the stored hash."""
    with app.app_context():
        user = AuthService().authenticate("sam", PASSWORD)
        assert user.username == "sam"


def test_us2_1_logged_in_user_opening_login_goes_to_dashboard(client):
    """an already signed-in user opening the login page is sent to the dashboard."""
    log_in(client)
    resp = client.get("/login")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/")


# US2.2 - wrong credentials show the error and stay logged out


def test_us2_2_wrong_password_shows_error(client):
    """a wrong password re-shows the form with the error and no session."""
    resp = log_in(client, password="wrong-password")
    assert resp.status_code == 200
    assert ERROR_TEXT in resp.data
    assert not is_logged_in(client)


def test_us2_2_unknown_username_shows_error(client):
    """an unknown username shows the same error and no session."""
    resp = log_in(client, username="nobody")
    assert resp.status_code == 200
    assert ERROR_TEXT in resp.data
    assert not is_logged_in(client)


@pytest.mark.parametrize(
    "username, password",
    [("alex", "wrong-password"), ("nobody", PASSWORD), ("alex", "password123!")],
)
def test_us2_2_service_rejects_bad_credentials(app, username, password):
    """the service raises the same error for a wrong password, unknown user or wrong case."""
    with app.app_context():
        with pytest.raises(InvalidCredentialsError) as err:
            AuthService().authenticate(username, password)
        assert str(err.value) == "invalid username or password"


def test_us2_2_empty_form_stays_logged_out(client):
    """an empty form is refused by validation and does not log anyone in."""
    resp = log_in(client, username="", password="")
    assert resp.status_code == 200
    assert not is_logged_in(client)


# US2.3 - logged out, protected pages redirect to login


@pytest.mark.parametrize("path", ["/", "/projects/1/board", "/projects/1/sprints"])
def test_us2_3_logged_out_redirects_to_login(client, path):
    """the dashboard and project pages redirect a signed-out visitor to the login page."""
    resp = client.get(path)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_us2_3_login_page_renders_form(client):
    """the login page itself is open to signed-out visitors and shows the form."""
    resp = client.get("/login")
    assert resp.status_code == 200
    assert b'id="login-username"' in resp.data
    assert b'id="login-password"' in resp.data


# US2.4 - log out ends the session and returns to login


def test_us2_4_logout_ends_session_and_returns_to_login(client):
    """clicking Log out redirects to the login page and the dashboard is closed again."""
    log_in(client)
    assert is_logged_in(client)
    resp = client.get("/logout")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/login")
    assert not is_logged_in(client)


def test_us2_4_nav_shows_logout_only_when_logged_in(client):
    """the navigation offers Log out to a signed-in user and Log in otherwise."""
    page = client.get("/login")
    assert b'id="nav-login"' in page.data
    assert b'id="nav-logout"' not in page.data
    log_in(client)
    page = client.get("/")
    assert b'id="nav-logout"' in page.data
    assert b'id="nav-login"' not in page.data
