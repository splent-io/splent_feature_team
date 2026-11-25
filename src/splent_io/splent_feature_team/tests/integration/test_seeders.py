"""Integration tests for the TeamSeeder.

The feature seeds a small sample team, so a new product's /team shows what
the page does; a product seeds its own people with a seeder that replaces
this one.
"""

import pytest

from splent_framework.db import db

from splent_io.splent_feature_team.models import Role, TeamMember
from splent_io.splent_feature_team.seeders import MEMBERS, ROLES, TeamSeeder


@pytest.fixture
def seeded(test_client):
    with test_client.application.app_context():
        TeamSeeder().run()
        yield


def test_every_member_belongs_to_a_section():
    assert {m["role"] for m in MEMBERS} <= set(ROLES)


def test_member_card_details_are_wellformed():
    """Every email is plain, every URL is http(s), labels never repeat."""
    for m in MEMBERS:
        email = m.get("email", "")
        if email:
            assert "@" in email and not email.startswith("mailto:"), m["name"]
        if m.get("link"):
            assert m["link"].startswith(("http://", "https://")), m["name"]
        labels = [link["label"] for link in m.get("links", [])]
        assert len(labels) == len(set(labels)), m["name"]
        for link in m.get("links", []):
            assert link["url"].startswith(("http://", "https://")), m["name"]


def test_the_sample_names_no_real_person_or_address():
    for m in MEMBERS:
        for value in (m.get("email", ""), m.get("link", "")):
            assert not value or "example.org" in value, m["name"]


def test_seeding_creates_the_sections_in_page_order(seeded):
    roles = Role.query.order_by(Role.order.asc()).all()
    assert [role.name for role in roles] == ROLES


def test_seeding_creates_every_member_in_order(seeded):
    members = TeamMember.query.order_by(TeamMember.order.asc()).all()
    assert db.session.query(TeamMember).count() == len(MEMBERS)
    assert [m.name for m in members] == [m["name"] for m in MEMBERS]


def test_a_member_carries_its_card_data(seeded):
    ada = TeamMember.query.filter_by(slug="ada-example").one()
    assert ada.position == "Professor"
    assert ada.affiliation == "Example University"
    assert ada.email == "ada@example.org"
    assert ada.link == "https://example.org/people/ada"
    assert [link["label"] for link in ada.links] == ["ORCID", "Website"]
    assert [role.name for role in ada.roles] == ["Faculty"]
    assert ada.photo == ""


def test_a_member_without_an_affiliation_has_none(seeded):
    alan = TeamMember.query.filter_by(slug="alan-sample").one()
    assert alan.affiliation == ""


def test_accented_names_get_clean_ascii_slugs(seeded):
    jose = TeamMember.query.filter_by(slug="jose-ejemplo").one()
    assert jose.name == "José Ejemplo"


def test_former_members_are_published_under_their_own_section(seeded):
    role = Role.query.filter_by(slug="former-members").one()
    former = role.members.all()
    assert former
    assert all(m.published for m in former)


def test_seeded_sections_carry_no_organisation_details(seeded):
    # The seeded sections are plain groups, so the public page renders them
    # as bare headings.
    for role in Role.query.all():
        assert not role.description, role.name
        assert not role.logo, role.name
        assert not role.link, role.name
