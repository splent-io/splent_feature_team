"""The team's entries in the menu registry.

The sidebar link of the panel was a hook that each shell had to draw, and
the public page had no entry at all, so a product drew its own. team now
registers both: Team in the site section, for everyone, and the panel's
screens in the admin section, for the accounts the panel lets in.
"""

import pytest
from flask_login import login_user
from splent_framework.db import db
from splent_framework.nav import menu_registry
from splent_framework.nav.menu_registry import get_menu_items, menu_sections

from splent_io.splent_feature_auth.models import User
from splent_io.splent_feature_auth.repositories import UserRepository


@pytest.fixture
def own_menus(test_app, monkeypatch, no_access_policies):
    """The registry's verdict alone: no product hide or order, no policy."""
    monkeypatch.setitem(test_app.config, menu_registry.LAYOUT_MENU_CONFIG, {})


def _entries(test_client, path="/", role=None, email=None):
    """{key: (section, entry)} of the sidebar for an account with ROLE."""
    user_id = None
    if role:
        with test_client.application.app_context():
            user_id = (
                UserRepository()
                .create(email=email, password="analytical", active=True, role=role)
                .id
            )
    with test_client.application.test_request_context(path):
        if user_id:
            login_user(db.session.get(User, user_id))
        return {
            entry["key"]: (section["key"], entry)
            for section in menu_sections()
            for entry in section["entries"]
        }


def test_both_entries_are_registered(test_app):
    items = {item.key: item for item in get_menu_items()}

    assert items["team"].section == "site"
    assert items["team"].endpoint == "team.index"
    assert items["team"].order == 50
    assert items["team_admin"].section == "admin"
    assert items["team_admin"].endpoint == "team.admin_index"
    assert items["team_admin"].order == 70


def test_team_is_in_the_site_section_for_visitors(test_client, own_menus):
    entries = _entries(test_client)

    section, entry = entries["team"]
    assert section == "site"
    assert entry["url"] == "/team"
    assert entry["icon"] == "users"
    assert "team_admin" not in entries


def test_team_is_current_on_a_member_profile(test_client, own_menus):
    entries = _entries(test_client, "/team/someone")

    assert entries["team"][1]["active"] is True


def test_a_plain_account_sees_team_but_not_the_panel(test_client, own_menus):
    entries = _entries(test_client, role="user", email="menu-user@example.com")

    assert entries["team"][0] == "site"
    assert "team_admin" not in entries


def test_an_admin_sees_the_panel_in_the_admin_section(test_client, own_menus):
    entries = _entries(
        test_client, "/admin/team/roles", role="admin", email="menu-admin@example.com"
    )

    section, entry = entries["team_admin"]
    assert section == "admin"
    assert entry["url"] == "/admin/team"
    assert entry["icon"] == "user-check"
    assert entry["active"] is True
    assert entries["team"][1]["active"] is False
