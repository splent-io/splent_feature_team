"""Only the panel's accounts manage the team.

The admin screens only asked for a login, so any registered account could
change the team, and the sidebar offered the link to everyone.
"""

from splent_io.splent_feature_auth.repositories import UserRepository


def _account(test_client, email, role):
    with test_client.application.app_context():
        user = UserRepository().create(
            email=email, password="analytical", active=True, role=role
        )
        return user.id


def _sign_in(test_client, email, role):
    user_id = _account(test_client, email, role)
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def test_anonymous_is_sent_to_log_in(test_client):
    response = test_client.get("/admin/team")
    assert response.status_code == 302


def test_a_plain_account_is_refused(test_client):
    _sign_in(test_client, "user-team@example.com", "user")
    assert test_client.get("/admin/team").status_code == 403


def test_an_admin_gets_in(test_client):
    _sign_in(test_client, "admin-team@example.com", "admin")
    assert test_client.get("/admin/team").status_code == 200


def test_the_sidebar_link_is_only_for_admins(test_client):
    from splent_io.splent_feature_team.hooks import team_admin_link

    user_id = _account(test_client, "other-team@example.com", "user")
    with test_client.application.test_request_context():
        from flask_login import login_user
        from splent_framework.db import db
        from splent_io.splent_feature_auth.models import User

        login_user(db.session.get(User, user_id))
        assert team_admin_link() == ""
