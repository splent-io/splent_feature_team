"""Integration tests for the TeamSeeder.

The seeder is the record of the DiversoLab team migrated from the old
WordPress site, so these tests pin down its shape rather than sample data.
"""

import os

import pytest

from splent_framework.db import db

from splent_io.splent_feature_team import seeders
from splent_io.splent_feature_team.models import Role, TeamMember
from splent_io.splent_feature_team.seeders import MEMBERS, ROLES, TeamSeeder


@pytest.fixture
def seeded(test_client):
    with test_client.application.app_context():
        TeamSeeder().run()
        yield


def test_the_seeder_data_holds_the_whole_team():
    assert len(ROLES) == 5
    assert len(MEMBERS) == 41
    counts = {role: 0 for role in ROLES}
    for m in MEMBERS:
        counts[m["role"]] += 1
    assert counts == {
        "Faculty": 10,
        "PhD & Master Students": 10,
        "Active Collaborators": 3,
        "Technical Staff": 4,
        "Former Members & Collaborators": 14,
    }


def test_every_member_photo_is_bundled():
    seed_dir = os.path.join(os.path.dirname(seeders.__file__), "seed_media")
    for m in MEMBERS:
        assert os.path.isfile(os.path.join(seed_dir, m["photo"])), m["name"]


def test_seeding_creates_the_five_sections_in_page_order(seeded):
    roles = Role.query.order_by(Role.order.asc()).all()
    assert [role.name for role in roles] == ROLES


def test_seeding_creates_every_member(seeded):
    assert db.session.query(TeamMember).count() == len(MEMBERS)


def test_members_keep_the_export_display_order(seeded):
    members = TeamMember.query.order_by(TeamMember.order.asc()).all()
    assert [m.name for m in members] == [m["name"] for m in MEMBERS]


def test_former_members_are_published_under_their_own_section(seeded):
    role = Role.query.filter_by(slug="former-members-collaborators").one()
    former = role.members.all()
    assert former
    assert all(m.published for m in former)


def test_a_known_member_carries_his_card_data(seeded):
    david = TeamMember.query.filter_by(slug="david-benavides").one()
    assert david.position == "Full Professor"
    assert david.affiliation == "Universidad de Sevilla"
    assert david.email == "benavides@us.es"
    assert david.link
    assert {link["label"] for link in david.links} == {
        "Google Scholar",
        "ORCID",
        "LinkedIn",
    }
    assert [role.name for role in david.roles] == ["Faculty"]
    if seeders.MediaService is not None:
        assert david.photo
    else:
        assert david.photo == ""


def test_accented_names_get_clean_ascii_slugs(seeded):
    jesus = TeamMember.query.filter_by(slug="jesus-moreno-leon").one()
    assert jesus.name == "Jesús Moreno León"


def test_david_romero_moved_to_faculty(seeded):
    david = TeamMember.query.filter_by(slug="david-romero-organvidez").one()
    assert david.position == "Substitute Lecturer"
    assert [role.name for role in david.roles] == ["Faculty"]
