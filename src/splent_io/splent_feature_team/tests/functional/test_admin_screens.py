"""A save the form refuses keeps what was typed, and the notices are in the
reader's language (splent_framework.admin.Panel)."""

import re

import pytest

from splent_framework.db import db
from splent_io.splent_feature_auth.repositories import UserRepository
from splent_io.splent_feature_team.models import Role, TeamMember


@pytest.fixture
def admin(test_client, no_access_policies):
    with test_client.application.app_context():
        user_id = (
            UserRepository()
            .create(
                email="screens-team@example.com",
                password="analytical",
                active=True,
                role="admin",
            )
            .id
        )
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True
    return test_client


def _notices(client):
    with client.session_transaction() as session:
        return [text for _kind, text in session.pop("_flashes", [])]


def test_adding_editing_and_removing(admin):
    form = {"name": "First", "bio": "Written", "order": "2"}
    assert admin.post("/admin/team/new", data=form).status_code == 302
    (added,) = _notices(admin)
    assert "First" in added
    with admin.application.app_context():
        item = TeamMember.query.one()
        item_id = item.id
        assert (item.name, item.bio, item.order) == ("First", "Written", 2)
    path = f"/admin/team/{item_id}"
    assert "Written" in admin.get(path + "/edit").get_data(as_text=True)
    admin.post(path + "/edit", data={**form, "name": "Second"})
    with admin.application.app_context():
        assert db.session.get(TeamMember, item_id).name == "Second"
    admin.post(path + "/delete")
    with admin.application.app_context():
        assert TeamMember.query.count() == 0
    updated, removed = _notices(admin)
    assert "Second" in updated and "Second" in removed


@pytest.mark.parametrize("screen", ["new", "edit"])
def test_a_refused_save_keeps_what_was_typed(admin, screen):
    with admin.application.app_context():
        item = TeamMember(name="Stored", slug="stored")
        db.session.add(item)
        db.session.commit()
        path = f"{item.id}/edit" if screen == "edit" else "new"

    response = admin.post(
        f"/admin/team/{path}", data={"name": "", "bio": "Typed at length"}
    )

    assert response.status_code == 400
    assert "Typed at length" in response.get_data(as_text=True)
    with admin.application.app_context():
        assert TeamMember.query.one().name == "Stored"


def test_the_roles_and_the_links_are_saved_and_come_back_after_a_refusal(admin):
    with admin.application.app_context():
        role = Role(name="Faculty", slug="faculty")
        db.session.add(role)
        db.session.commit()
        role_id = role.id
    form = {"name": "Ada", "roles": role_id, "links": "Web|https://ada.example"}
    admin.post("/admin/team/new", data=form)
    with admin.application.app_context():
        ada = TeamMember.query.one()
        assert [role.name for role in ada.roles] == ["Faculty"]
        assert ada.links == [{"label": "Web", "url": "https://ada.example"}]

    page = admin.post("/admin/team/new", data={**form, "name": ""})
    html = page.get_data(as_text=True)
    assert "Web|https://ada.example" in html
    assert re.search(rf'id="role-{role_id}" checked', html)
