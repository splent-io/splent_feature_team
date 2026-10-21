"""A member's stored bio reaches the profile cleaned, and names stay data.

The profile printed the bio with | safe, so anyone who could edit a member
could put a script on the public page. It now goes through the framework's
rich_text filter, which keeps the formatting an editor writes and drops
scripts, event handlers and javascript: links.

The delete buttons in the panel wrote the member's name and the role's name
inside their inline confirm(), so a name with a quote ended the script's
string and the rest of the name ran as script. The names now travel in a
data attribute the confirm reads.
"""

from html.parser import HTMLParser

import pytest

from splent_framework.db import db
from splent_io.splent_feature_auth.repositories import UserRepository
from splent_io.splent_feature_team.models import Role, TeamMember

# Ordinary formatting, then the three ways a stored body could run a script.
# Each hostile part carries a marker the page must not show.
BODY = (
    "<p>Plain <strong>bold</strong> and <em>italic</em> text with "
    '<a href="https://example.org/docs">a link</a>.</p>'
    "<ul><li>One item</li></ul>"
    '<script>document.title = "stored-script"</script>'
    '<img src="/static/photo.png" alt="A photo" '
    "onerror=\"alert('stored-onerror')\">"
    "<a href=\"javascript:alert('stored-js-link')\">A bad link</a>"
)

# What the cleaned body keeps, as the page writes it.
KEPT = (
    "<strong>bold</strong>",
    "<em>italic</em>",
    'href="https://example.org/docs"',
    "<li>One item</li>",
    'src="/static/photo.png"',
    "A bad link",
)

DROPPED = ("stored-script", "stored-onerror", "stored-js-link")

# Names that would end a single or a double quoted string, and the form.
NAME = "Ada \"the first\" O'Neil </form><script>alert('name')</script>"
ROLE = "Friends \"of\" the lab's </form><script>alert('role')</script>"


class _Forms(HTMLParser):
    """The attributes of every form on a page, decoded as a browser does."""

    def __init__(self):
        super().__init__()
        self.forms = []

    def handle_starttag(self, tag, attrs):
        if tag == "form":
            self.forms.append(dict(attrs))


def _form(html, action):
    parser = _Forms()
    parser.feed(html)
    return next(form for form in parser.forms if form.get("action") == action)


@pytest.fixture(autouse=True)
def _own_gate(no_access_policies):
    """The panel's own roles decide, with no access policy."""


def _member(test_client, name="Ada Lovelace", bio=BODY):
    with test_client.application.app_context():
        member = TeamMember(name=name, slug="ada-lovelace", bio=bio, published=True)
        db.session.add(member)
        db.session.commit()
        return member.id


def _role(test_client, name):
    with test_client.application.app_context():
        role = Role(name=name, slug="friends", order=1)
        db.session.add(role)
        db.session.commit()
        return role.id


def _sign_in_as_admin(test_client):
    with test_client.application.app_context():
        user = UserRepository().create(
            email="stored-html-team@example.com",
            password="analytical",
            active=True,
            role="admin",
        )
        user_id = user.id
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def test_the_profile_cleans_the_stored_bio(test_client):
    _member(test_client)
    response = test_client.get("/team/ada-lovelace")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    for kept in KEPT:
        assert kept in html
    for marker in DROPPED:
        assert marker not in html


def test_the_member_delete_confirm_reads_a_quoted_name_as_data(test_client):
    member_id = _member(test_client, name=NAME, bio="<p>x</p>")
    _sign_in_as_admin(test_client)
    response = test_client.get("/admin/team")
    assert response.status_code == 200
    form = _form(response.get_data(as_text=True), f"/admin/team/{member_id}/delete")
    # The script is the same whatever the name, and the name is its text.
    assert form["onsubmit"] == "return confirm(this.dataset.confirm)"
    assert form["data-confirm"] == f"Remove {NAME}?"


def test_the_role_delete_confirm_reads_a_quoted_name_as_data(test_client):
    role_id = _role(test_client, ROLE)
    _sign_in_as_admin(test_client)
    response = test_client.get("/admin/team/roles")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    form = _form(html, f"/admin/team/roles/{role_id}/delete")
    assert form["onsubmit"] == "return confirm(this.dataset.confirm)"
    assert form["data-confirm"] == f"Delete role {ROLE}?"
