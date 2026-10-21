"""A member who is not published stays in the panel.

The profile at /team/<slug> served any member, published or not, to anyone
who knew or guessed the slug, while the list showed published members only.
It is now a 404 for the public, and the panel's accounts preview it there,
told that the public does not see it.
"""

import pytest
from flask_babel import gettext
from markupsafe import escape

from splent_framework.db import db
from splent_io.splent_feature_auth.repositories import UserRepository
from splent_io.splent_feature_team.models import Role, TeamMember

NOT_PUBLISHED = "This member is not published and is not visible to the public."


@pytest.fixture(autouse=True)
def _own_gate(no_access_policies):
    """The panel's own roles decide, with no access policy."""


def _sign_in(test_client, role="admin"):
    with test_client.application.app_context():
        user = UserRepository().create(
            email=f"unpublished-{role}-team@example.com",
            password="analytical",
            active=True,
            role=role,
        )
        user_id = user.id
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def _members(test_client):
    """Ada, who is not published, and Alan, who is, under one role."""
    with test_client.application.app_context():
        role = Role(name="Faculty", slug="faculty", order=1)
        ada = TeamMember(name="Ada Lovelace", slug="ada-lovelace", published=False)
        alan = TeamMember(name="Alan Turing", slug="alan-turing", published=True)
        ada.roles = [role]
        alan.roles = [role]
        db.session.add_all([role, ada, alan])
        db.session.commit()


def _notice(test_client):
    """The notice in the language the product answers in, as a page shows it."""
    with test_client.application.test_request_context():
        return str(escape(gettext(NOT_PUBLISHED)))


@pytest.mark.parametrize("role", [None, "user"])
def test_a_member_who_is_not_published_is_not_served(test_client, role):
    _members(test_client)
    if role:
        _sign_in(test_client, role)

    response = test_client.get("/team/ada-lovelace")

    assert response.status_code == 404
    assert b"Ada Lovelace" not in response.data
    assert test_client.get("/team/alan-turing").status_code == 200


def test_the_panel_previews_a_member_who_is_not_published(test_client):
    _members(test_client)
    _sign_in(test_client)
    notice = _notice(test_client)

    preview = test_client.get("/team/ada-lovelace")

    assert preview.status_code == 200
    assert "Ada Lovelace" in preview.get_data(as_text=True)
    assert notice in preview.get_data(as_text=True)
    # A published member carries no notice, and the list stays the public one.
    assert notice not in test_client.get("/team/alan-turing").get_data(as_text=True)
    assert b"Ada Lovelace" not in test_client.get("/team").data
