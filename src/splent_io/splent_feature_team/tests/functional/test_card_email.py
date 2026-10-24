"""TEAM_CARD_EMAIL_ADDRESS, what a member's card on /team calls the address.

The card linked a member's address as the word "Email", which keeps the
row of links under the name short, so a product whose cards show the
address itself, as uvlhub.io's do, had to draw team/list.html again. The
setting shows the address instead, linked the same way. The member's own
page shows the address either way.

The product under test may set TEAM_CARD_EMAIL_ADDRESS, so each test sets it.
"""

from html.parser import HTMLParser

import pytest
from flask_babel import gettext

from splent_framework.db import db
from splent_io.splent_feature_team.models import Role, TeamMember

ADDRESS = "ada@example.org"


class _Mailto(HTMLParser):
    """Each mailto: link on a page, as (attributes, text)."""

    def __init__(self):
        super().__init__()
        self.links = []
        self._open = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and (attrs.get("href") or "").startswith("mailto:"):
            self._open = [attrs, ""]
            self.links.append(self._open)

    def handle_data(self, data):
        if self._open is not None:
            self._open[1] += data

    def handle_endtag(self, tag):
        if tag == "a" and self._open is not None:
            self._open[1] = self._open[1].strip()
            self._open = None


def _mailto(html):
    """The links of a page to the member's address, as (attributes, text)."""
    parser = _Mailto()
    parser.feed(html)
    return [
        (attrs, text)
        for attrs, text in parser.links
        if attrs["href"] == f"mailto:{ADDRESS}"
    ]


@pytest.fixture
def member(test_client):
    """A published member with an address."""
    with test_client.application.app_context():
        role = Role(name="Faculty", slug="faculty", order=1)
        person = TeamMember(name="Ada Lovelace", slug="ada-lovelace", email=ADDRESS)
        person.roles = [role]
        db.session.add_all([role, person])
        db.session.commit()


def _team(test_client):
    response = test_client.get("/team")
    assert response.status_code == 200
    return response.get_data(as_text=True)


def test_by_default_the_card_links_the_word(test_client, member, monkeypatch):
    monkeypatch.setitem(
        test_client.application.config, "TEAM_CARD_EMAIL_ADDRESS", False
    )

    with test_client.application.test_request_context("/"):
        word = gettext("Email")
    [(_attrs, text)] = _mailto(_team(test_client))

    assert text == word


def test_the_setting_shows_the_address(test_client, member, monkeypatch):
    monkeypatch.setitem(test_client.application.config, "TEAM_CARD_EMAIL_ADDRESS", True)

    [(attrs, text)] = _mailto(_team(test_client))

    assert text == ADDRESS
    # Written as typed, not in the capitals of the labels beside it.
    assert "member-card__email" in attrs["class"].split()


@pytest.mark.parametrize("on", [False, True])
def test_the_members_page_shows_the_address_either_way(
    test_client, member, monkeypatch, on
):
    monkeypatch.setitem(test_client.application.config, "TEAM_CARD_EMAIL_ADDRESS", on)

    response = test_client.get("/team/ada-lovelace")

    assert response.status_code == 200
    assert ADDRESS in [
        text for _attrs, text in _mailto(response.get_data(as_text=True))
    ]
