"""A member's addresses are checked on save and drawn through safe_url.

The member form stored whatever photo and profile links it was given, and
the public pages put them in a src and in an href, so a javascript: link
saved there ran in the browser of whoever clicked it. The form now refuses
them the way the role form refuses a bad logo or website, and shows the
form again with what was typed. Every stored address on the pages also
goes through the framework's safe_url filter, so one written before the
form checked it points nowhere.

The form has no field for the member's website, and saving it wiped the
website a seeder had set. It is now only changed when it is posted.
"""

from html.parser import HTMLParser

import pytest
from flask_babel import gettext
from markupsafe import escape

from splent_framework.db import db
from splent_io.splent_feature_auth.repositories import UserRepository
from splent_io.splent_feature_team.models import Role, TeamMember

BAD = "javascript:alert('stored')"

LINKS_REFUSED = "Each link must be an address that starts with http:// or https://."
PHOTO_REFUSED = (
    "The photo must be an address that starts with http:// or https://, "
    "or a path on this site that starts with /."
)
WEBSITE_REFUSED = "The website must be an address that starts with http:// or https://."


class _Elements(HTMLParser):
    """The attributes of every a and img on a page, decoded as a browser does."""

    def __init__(self):
        super().__init__()
        self.links = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))
        elif tag == "img":
            self.images.append(dict(attrs))


def _elements(html):
    parser = _Elements()
    parser.feed(html)
    return parser


@pytest.fixture(autouse=True)
def _own_gate(no_access_policies):
    """The panel's own roles decide, with no access policy."""


def _translated(test_client, message):
    """``message`` in the language the product answers in, as a page shows it."""
    with test_client.application.test_request_context():
        return str(escape(gettext(message)))


def _sign_in(test_client, role="admin"):
    with test_client.application.app_context():
        user = UserRepository().create(
            email=f"addresses-{role}-team@example.com",
            password="analytical",
            active=True,
            role=role,
        )
        user_id = user.id
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def _member(test_client, published=True, **fields):
    """A member under a role, so the public list shows them."""
    with test_client.application.app_context():
        role = Role(name="Faculty", slug="faculty", order=1)
        member = TeamMember(
            name="Ada Lovelace", slug="ada-lovelace", published=published, **fields
        )
        member.roles = [role]
        db.session.add_all([role, member])
        db.session.commit()
        return member.id


def _get(test_client, member_id):
    with test_client.application.app_context():
        return db.session.get(TeamMember, member_id)


def _count(test_client):
    with test_client.application.app_context():
        return TeamMember.query.count()


# =====================================================================
# The member form refuses an address the pages would run
# =====================================================================
def test_a_new_member_with_a_javascript_photo_is_not_created(test_client):
    _sign_in(test_client)

    response = test_client.post(
        "/admin/team/new",
        data={
            "name": "Grace Hopper",
            "position": "Rear Admiral",
            "photo": BAD,
            "links": "ORCID|https://orcid.org/0000-0001",
            "published": "on",
        },
    )

    assert response.status_code == 400
    html = response.get_data(as_text=True)
    assert _translated(test_client, PHOTO_REFUSED) in html
    # The form comes back with what was typed.
    assert 'value="Grace Hopper"' in html
    assert 'value="Rear Admiral"' in html
    assert f'value="{escape(BAD)}"' in html
    assert "ORCID|https://orcid.org/0000-0001" in html
    assert _count(test_client) == 0


def test_a_javascript_profile_link_is_refused_and_the_member_kept(test_client):
    member_id = _member(
        test_client, links=[{"label": "ORCID", "url": "https://orcid.org/1"}]
    )
    _sign_in(test_client)

    response = test_client.post(
        f"/admin/team/{member_id}/edit",
        data={
            "name": "Renamed",
            "links": f"ORCID|https://orcid.org/1\nClick me|{BAD}",
        },
    )

    assert response.status_code == 400
    html = response.get_data(as_text=True)
    assert _translated(test_client, LINKS_REFUSED) in html
    assert 'value="Renamed"' in html
    assert f"Click me|{escape(BAD)}" in html
    member = _get(test_client, member_id)
    assert member.name == "Ada Lovelace"
    assert member.links == [{"label": "ORCID", "url": "https://orcid.org/1"}]


@pytest.mark.parametrize(
    "line", [BAD, "data:text/html,<script>alert(1)</script>", "www.example.org"]
)
def test_a_profile_link_that_is_not_http_is_refused(test_client, line):
    _sign_in(test_client)

    response = test_client.post(
        "/admin/team/new", data={"name": "Grace Hopper", "links": line}
    )

    assert _translated(test_client, LINKS_REFUSED) in response.get_data(as_text=True)
    assert _count(test_client) == 0


def test_a_posted_javascript_website_is_refused(test_client):
    """The form has no website field, but a hand-made request can post one."""
    member_id = _member(test_client, link="https://keep.example")
    _sign_in(test_client)

    response = test_client.post(
        f"/admin/team/{member_id}/edit", data={"name": "Ada Lovelace", "link": BAD}
    )

    assert _translated(test_client, WEBSITE_REFUSED) in response.get_data(as_text=True)
    assert _get(test_client, member_id).link == "https://keep.example"


def test_https_addresses_and_a_site_path_are_stored(test_client):
    member_id = _member(test_client)
    _sign_in(test_client)

    response = test_client.post(
        f"/admin/team/{member_id}/edit",
        data={
            "name": "Ada Lovelace",
            "photo": "/static/uploads/ada.jpg",
            "links": "ORCID|https://orcid.org/1\nhttp://example.org/ada",
            "published": "on",
        },
    )

    assert response.status_code == 302
    member = _get(test_client, member_id)
    assert member.photo == "/static/uploads/ada.jpg"
    assert member.links == [
        {"label": "ORCID", "url": "https://orcid.org/1"},
        {"label": "Link", "url": "http://example.org/ada"},
    ]
    page = _elements(test_client.get("/team/ada-lovelace").get_data(as_text=True))
    assert {"https://orcid.org/1", "http://example.org/ada"} <= {
        a.get("href") for a in page.links
    }
    assert "/static/uploads/ada.jpg" in {img.get("src") for img in page.images}


def test_editing_a_member_keeps_the_website_the_form_does_not_show(test_client):
    member_id = _member(test_client, link="https://seeded.example/ada")
    _sign_in(test_client)

    response = test_client.post(
        f"/admin/team/{member_id}/edit",
        data={"name": "Ada Lovelace", "position": "Countess", "published": "on"},
    )

    assert response.status_code == 302
    member = _get(test_client, member_id)
    assert member.position == "Countess"
    assert member.link == "https://seeded.example/ada"


# =====================================================================
# An address stored before the form checked it points nowhere
# =====================================================================
def _stored_bad_member(test_client):
    _member(
        test_client,
        photo=BAD,
        link=BAD,
        links=[{"label": "ORCID", "url": BAD}],
    )
    with test_client.application.app_context():
        role = Role.query.filter_by(slug="faculty").one()
        role.logo = BAD
        role.link = BAD
        db.session.commit()


@pytest.mark.parametrize("path", ["/team", "/team/ada-lovelace"])
def test_a_stored_javascript_address_renders_empty(test_client, path):
    _stored_bad_member(test_client)

    response = test_client.get(path)

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "javascript:" not in html
    page = _elements(html)
    # The links are still there, pointing nowhere, and so are the images.
    assert sum(1 for a in page.links if a.get("href") == "") >= 2
    assert any(img.get("src") == "" for img in page.images)


def test_the_panel_draws_a_stored_javascript_address_empty(test_client):
    _stored_bad_member(test_client)
    _sign_in(test_client)

    for path in ("/admin/team", "/admin/team/roles"):
        html = test_client.get(path).get_data(as_text=True)
        assert "javascript:" not in html
        assert any(img.get("src") == "" for img in _elements(html).images)


def test_a_stored_https_address_is_kept(test_client):
    _member(
        test_client,
        photo="https://cdn.example.org/ada.jpg",
        link="https://ada.example",
        links=[{"label": "ORCID", "url": "https://orcid.org/1"}],
    )

    page = _elements(test_client.get("/team/ada-lovelace").get_data(as_text=True))

    assert {"https://ada.example", "https://orcid.org/1"} <= {
        a.get("href") for a in page.links
    }
    assert "https://cdn.example.org/ada.jpg" in {img.get("src") for img in page.images}
