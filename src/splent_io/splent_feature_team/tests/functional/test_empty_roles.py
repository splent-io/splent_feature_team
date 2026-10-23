"""TEAM_SHOW_EMPTY_ROLES lists the roles nobody published is listed under.

/team skipped a role without published members, so a product whose roles
stand for organisations, each with its logo and description, built its own
list of every role to keep their cards. The setting gives the page that
list instead.
"""

import pytest
from flask import template_rendered
from splent_framework.db import db

from splent_io.splent_feature_team.models import Role, TeamMember


@pytest.fixture
def roles(test_client):
    """A role with a published member and one without anybody published."""
    with test_client.application.app_context():
        staffed = Role(name="Faculty", slug="faculty", order=1)
        empty = Role(name="Partner lab", slug="partner-lab", order=2)
        hidden = TeamMember(name="Kept back", slug="kept-back", published=False)
        hidden.roles = [empty]
        person = TeamMember(name="Ada Lovelace", slug="ada-lovelace")
        person.roles = [staffed]
        db.session.add_all([staffed, empty, hidden, person])
        db.session.commit()


def _groups(test_client):
    """{role name: member names} the /team page was rendered with."""
    seen = []

    def record(sender, template, context, **extra):
        if template.name == "team/list.html":
            seen.append(context["groups"])

    with template_rendered.connected_to(record, test_client.application):
        assert test_client.get("/team").status_code == 200
    [groups] = seen
    return {role.name: [m.name for m in members] for role, members in groups.items()}


def test_by_default_a_role_without_published_members_is_left_out(
    test_client, roles, monkeypatch
):
    monkeypatch.setitem(test_client.application.config, "TEAM_SHOW_EMPTY_ROLES", False)

    assert _groups(test_client) == {"Faculty": ["Ada Lovelace"]}


def test_the_setting_lists_it_with_nobody(test_client, roles, monkeypatch):
    monkeypatch.setitem(test_client.application.config, "TEAM_SHOW_EMPTY_ROLES", True)

    assert _groups(test_client) == {"Faculty": ["Ada Lovelace"], "Partner lab": []}
