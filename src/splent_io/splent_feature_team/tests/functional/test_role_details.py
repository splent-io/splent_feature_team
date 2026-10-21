"""A role can describe the organisation it stands for.

Products that group their people by organisation show each group with a
description, a logo and a website. The three are optional, and a role
without them renders exactly as before.
"""

from flask_babel import gettext
from markupsafe import escape

from splent_framework.db import db
from splent_io.splent_feature_auth.repositories import UserRepository
from splent_io.splent_feature_media.models import MediaItem
from splent_io.splent_feature_team.models import Role, TeamMember


def _sign_in(test_client, email="admin-roles@example.com", role="admin"):
    with test_client.application.app_context():
        user = UserRepository().create(
            email=email, password="analytical", active=True, role=role
        )
        user_id = user.id
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def _role(test_client, name="University of Somewhere", member=True, **details):
    """A role with one published member, so the public page lists it."""
    with test_client.application.app_context():
        role = Role(name=name, slug=name.lower().replace(" ", "-"), order=1, **details)
        db.session.add(role)
        if member:
            person = TeamMember(name="Ada Lovelace", slug="ada-lovelace")
            person.roles = [role]
            db.session.add(person)
        db.session.commit()
        return role.id


def _get(test_client, role_id):
    with test_client.application.app_context():
        return db.session.get(Role, role_id)


def _translated(test_client, message, **variables):
    """``message`` in the language the product answers in, as a page shows it.

    The panel speaks the product's language, Spanish in some products, so
    a test that looks for an English message would only pass in the others.
    """
    with test_client.application.test_request_context():
        return str(escape(gettext(message, **variables)))


# =====================================================================
# Public list
# =====================================================================
def test_a_plain_role_renders_as_the_bare_heading_it_was(test_client):
    _role(test_client, name="Faculty")

    html = test_client.get("/team").get_data(as_text=True)

    assert (
        '<h2 class="section-title">Faculty</h2>\n    <div class="member-grid">' in html
    )
    assert "team-group" not in html


def test_a_role_shows_its_description_logo_and_website(test_client):
    _role(
        test_client,
        description="Maintains the platform and runs its services.",
        logo="/static/uploads/somewhere.svg",
        link="https://www.somewhere.example/",
    )

    html = test_client.get("/team").get_data(as_text=True)

    assert 'class="team-group"' in html
    assert '<h2 class="section-title">University of Somewhere</h2>' in html
    assert "Maintains the platform and runs its services." in html
    assert 'src="/static/uploads/somewhere.svg"' in html
    assert 'href="https://www.somewhere.example/"' in html
    # The address reads without its scheme or trailing slash.
    assert ">www.somewhere.example</a>" in html


def test_a_description_alone_is_enough_for_the_header(test_client):
    _role(test_client, description="Responsible for research.")

    html = test_client.get("/team").get_data(as_text=True)

    assert 'class="team-group"' in html
    assert "Responsible for research." in html
    assert "team-group__logo" not in html
    assert "team-group__website" not in html


def test_the_description_is_escaped(test_client):
    _role(test_client, description="<script>alert(1)</script>")

    html = test_client.get("/team").get_data(as_text=True)

    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


# =====================================================================
# Admin
# =====================================================================
def test_the_details_form_is_only_for_admins(test_client):
    role_id = _role(test_client)
    url = f"/admin/team/roles/{role_id}/edit"

    assert test_client.get(url).status_code == 302

    _sign_in(test_client, email="plain-roles@example.com", role="user")
    assert test_client.get(url).status_code == 403


def test_the_details_form_edits_description_logo_and_website(test_client):
    role_id = _role(test_client, description="Old text")
    with test_client.application.app_context():
        db.session.add(
            MediaItem(
                filename="somewhere.png",
                url="/static/uploads/somewhere.png",
                mime_type="image/png",
            )
        )
        db.session.commit()
    _sign_in(test_client)

    response = test_client.get(f"/admin/team/roles/{role_id}/edit")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'name="description"' in html and "Old text" in html
    assert 'name="link"' in html
    # The shared media picker offers the library's images by URL.
    assert 'name="logo" value="/static/uploads/somewhere.png"' in html


def test_saving_the_details_form_stores_the_details(test_client):
    role_id = _role(test_client)
    _sign_in(test_client)

    response = test_client.post(
        f"/admin/team/roles/{role_id}/edit",
        data={
            "name": "University of Elsewhere",
            "order": "3",
            "description": "  Responsible for the parser.  ",
            "logo": "/static/uploads/elsewhere.png",
            "link": "https://elsewhere.example",
        },
    )

    assert response.status_code == 302
    role = _get(test_client, role_id)
    assert role.name == "University of Elsewhere"
    assert role.order == 3
    assert role.description == "Responsible for the parser."
    assert role.logo == "/static/uploads/elsewhere.png"
    assert role.link == "https://elsewhere.example"


def test_the_quick_edit_on_the_list_keeps_the_details(test_client):
    role_id = _role(
        test_client,
        description="Keep me",
        logo="/static/uploads/keep.png",
        link="https://keep.example",
    )
    _sign_in(test_client)

    test_client.post(
        f"/admin/team/roles/{role_id}/edit", data={"name": "Renamed", "order": "2"}
    )

    role = _get(test_client, role_id)
    assert role.name == "Renamed"
    assert role.description == "Keep me"
    assert role.logo == "/static/uploads/keep.png"
    assert role.link == "https://keep.example"


def test_choosing_no_image_clears_the_logo(test_client):
    role_id = _role(test_client, logo="/static/uploads/old.png")
    _sign_in(test_client)

    test_client.post(
        f"/admin/team/roles/{role_id}/edit",
        data={"name": "University of Somewhere", "description": "", "logo": ""},
    )

    assert _get(test_client, role_id).logo == ""


def test_the_roles_list_links_to_the_details_form(test_client):
    role_id = _role(test_client, description="Shown as a summary")
    _sign_in(test_client)

    html = test_client.get("/admin/team/roles").get_data(as_text=True)

    assert f'href="/admin/team/roles/{role_id}/edit"' in html
    assert "Shown as a summary" in html


def test_a_new_role_takes_a_description_when_given(test_client):
    _sign_in(test_client)

    test_client.post(
        "/admin/team/roles",
        data={"name": "Partner Lab", "order": "1", "description": "Joint research"},
    )
    test_client.post("/admin/team/roles", data={"name": "Faculty", "order": "2"})

    with test_client.application.app_context():
        lab = Role.query.filter_by(slug="partner-lab").one()
        faculty = Role.query.filter_by(slug="faculty").one()
        assert lab.description == "Joint research"
        assert not faculty.description and not faculty.logo and not faculty.link


# =====================================================================
# Addresses the public page would put in an href or a src
# =====================================================================
def test_a_website_that_is_not_http_is_refused_with_a_form_error(test_client):
    role_id = _role(test_client, link="https://keep.example")
    _sign_in(test_client)

    response = test_client.post(
        f"/admin/team/roles/{role_id}/edit",
        data={
            "name": "Renamed",
            "order": "5",
            "description": "New text",
            "link": "javascript:alert(document.cookie)",
        },
    )

    # The form comes back with the message and with what was typed.
    assert response.status_code == 200
    form = response.get_data(as_text=True)
    assert (
        _translated(
            test_client,
            "The website must be an address that starts with http:// or https://.",
        )
        in form
    )
    assert 'value="Renamed"' in form
    assert 'value="5"' in form
    assert ">New text</textarea>" in form
    assert 'value="javascript:alert(document.cookie)"' in form
    role = _get(test_client, role_id)
    assert role.name == "University of Somewhere"
    assert role.order == 1
    assert role.description != "New text"
    assert role.link == "https://keep.example"
    html = test_client.get("/team").get_data(as_text=True)
    assert "javascript:" not in html


def test_a_logo_longer_than_its_column_is_refused_with_a_form_error(test_client):
    role_id = _role(test_client, logo="/static/uploads/keep.png")
    _sign_in(test_client)

    response = test_client.post(
        f"/admin/team/roles/{role_id}/edit",
        data={
            "name": "University of Somewhere",
            "logo": "https://cdn.example.org/" + "a" * 600 + ".png",
        },
        follow_redirects=True,
    )

    assert _translated(
        test_client,
        "The logo address can be at most %(max)d characters long.",
        max=512,
    ) in response.get_data(as_text=True)
    assert _get(test_client, role_id).logo == "/static/uploads/keep.png"


def test_a_new_role_with_a_bad_address_is_not_created(test_client):
    _sign_in(test_client)

    response = test_client.post(
        "/admin/team/roles",
        data={"name": "Partner Lab", "order": "1", "link": "javascript:alert(1)"},
        follow_redirects=True,
    )

    assert _translated(
        test_client,
        "The website must be an address that starts with http:// or https://.",
    ) in response.get_data(as_text=True)
    with test_client.application.app_context():
        assert Role.query.filter_by(slug="partner-lab").first() is None
