"""
tests for user account registration (US1).

Authors: Isabella Eaton
"""

from app.extensions import db
from app.models import User


def test_register_valid_account_redirects_to_login(client):
    """US1.1: unique valid credentials create user and redirect to login."""
    response = client.post(
        "/register",
        data={
            "username": "new_us1_user",
            "email": "new_us1@example.com",
            "password": "StrongPassword123",
        },
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

    with client.application.app_context():
        created = db.session.execute(
            db.select(User).filter_by(username="new_us1_user")
        ).scalar_one_or_none()
        assert created is not None
        assert created.email == "new_us1@example.com"


def test_register_duplicate_username_or_email_rejected(client):
    """US1.2: duplicate username or email shows error and creates no user."""
    res_user = client.post(
        "/register",
        data={
            "username": "alex",
            "email": "unique_dup_test@example.com",
            "password": "StrongPassword123",
        },
    )
    assert res_user.status_code == 200
    assert "username already taken" in res_user.get_data(as_text=True).lower()

    res_email = client.post(
        "/register",
        data={
            "username": "unique_dup_user",
            "email": "alex@taskboard.local",
            "password": "StrongPassword123",
        },
    )
    assert res_email.status_code == 200
    assert "email already registered" in res_email.get_data(as_text=True).lower()

    with client.application.app_context():
        assert db.session.execute(
            db.select(User).filter_by(username="unique_dup_user")
        ).scalar_one_or_none() is None


def test_register_empty_fields_or_short_password_rejected(client):
    """US1.3: empty fields or password < 8 chars show error and save nothing."""
    res_empty = client.post(
        "/register",
        data={"username": "", "email": "", "password": ""},
    )
    assert res_empty.status_code == 200
    empty_html = res_empty.get_data(as_text=True).lower()
    assert "username is required" in empty_html
    assert "email is required" in empty_html
    assert "password is required" in empty_html

    res_short = client.post(
        "/register",
        data={
            "username": "short_pw_user",
            "email": "short_pw@example.com",
            "password": "1234567",
        },
    )
    assert res_short.status_code == 200
    short_html = res_short.get_data(as_text=True).lower()
    assert "password must be at least 8 characters" in short_html

    with client.application.app_context():
        assert db.session.execute(
            db.select(User).filter_by(username="short_pw_user")
        ).scalar_one_or_none() is None


def test_register_stores_hashed_password_never_plaintext(client):
    """US1.4: password is stored as a hash and never in plain text."""
    raw_password = "SecretHashPassword123"
    client.post(
        "/register",
        data={
            "username": "hash_test_user",
            "email": "hash_test@example.com",
            "password": raw_password,
        },
    )

    with client.application.app_context():
        user = db.session.execute(
            db.select(User).filter_by(username="hash_test_user")
        ).scalar_one_or_none()
        assert user is not None
        assert user.password_hash != raw_password
        assert raw_password not in user.password_hash
        assert user.check_password(raw_password) is True
