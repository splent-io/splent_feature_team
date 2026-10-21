"""Unit tests for how the role forms apply the optional section details."""

from types import SimpleNamespace

import pytest
from werkzeug.datastructures import MultiDict

from splent_io.splent_feature_team.routes import URL_MAX_LENGTH, _apply_role_details

# The messages of a refused address are translated, which needs a request.
pytestmark = pytest.mark.usefixtures("request_ctx")


@pytest.fixture
def request_ctx(test_app):
    with test_app.test_request_context():
        yield


def _role(**details):
    return SimpleNamespace(
        description=details.get("description", "Text"),
        logo=details.get("logo", "/logo.png"),
        link=details.get("link", "https://example.org"),
    )


def test_fields_in_the_form_are_stored_trimmed():
    role = _role()
    _apply_role_details(
        role,
        MultiDict(
            {"description": " New ", "logo": " /new.png ", "link": " https://new "}
        ),
    )
    assert (role.description, role.logo, role.link) == (
        "New",
        "/new.png",
        "https://new",
    )


def test_fields_missing_from_the_form_are_left_alone():
    role = _role()
    _apply_role_details(role, MultiDict({"name": "Faculty", "order": "1"}))
    assert (role.description, role.logo, role.link) == (
        "Text",
        "/logo.png",
        "https://example.org",
    )


def test_an_empty_field_clears_its_value():
    role = _role()
    _apply_role_details(role, MultiDict({"logo": ""}))
    assert role.logo == ""
    assert role.description == "Text"


# =====================================================================
# Only addresses that are safe in an href or a src are stored
# =====================================================================
@pytest.mark.parametrize(
    "link",
    [
        "javascript:alert(1)",
        "JavaScript:alert(1)",
        "java\tscript:alert(1)",
        "data:text/html,<script>alert(1)</script>",
        "ftp://files.example.org",
        "www.example.org",
        "/a/path/on/the/site",
        "https://",
        "https://example.org/\x00",
        "http://[::1",
    ],
)
def test_a_website_that_is_not_an_http_address_is_refused(link):
    role = _role()

    errors = _apply_role_details(role, MultiDict({"link": link}))

    assert len(errors) == 1
    assert "http://" in errors[0]
    assert role.link == "https://example.org"


@pytest.mark.parametrize(
    "logo",
    [
        "javascript:alert(1)",
        "data:image/svg+xml,<svg onload=alert(1)>",
        "//elsewhere.example/logo.png",
        "/\\elsewhere.example/logo.png",
        "logo.png",
    ],
)
def test_a_logo_that_is_neither_an_http_address_nor_a_site_path_is_refused(logo):
    role = _role()

    errors = _apply_role_details(role, MultiDict({"logo": logo}))

    assert len(errors) == 1
    assert role.logo == "/logo.png"


@pytest.mark.parametrize(
    "logo",
    [
        "/static/uploads/logo.png",
        "https://cdn.example.org/logo.svg",
        "HTTP://cdn.example.org/logo.svg",
    ],
)
def test_a_logo_may_be_an_http_address_or_a_path_on_the_site(logo):
    role = _role()

    assert _apply_role_details(role, MultiDict({"logo": logo})) == []
    assert role.logo == logo


def test_a_website_in_capitals_is_still_an_http_address():
    role = _role()

    assert _apply_role_details(role, MultiDict({"link": "HTTPS://Example.org"})) == []
    assert role.link == "HTTPS://Example.org"


@pytest.mark.parametrize("field", ["logo", "link"])
def test_an_address_longer_than_its_column_is_refused_not_cut(field):
    role = _role()
    before = getattr(role, field)
    value = "https://example.org/" + "a" * URL_MAX_LENGTH

    errors = _apply_role_details(role, MultiDict({field: value}))

    assert len(errors) == 1
    assert str(URL_MAX_LENGTH) in errors[0]
    assert getattr(role, field) == before


@pytest.mark.parametrize("field", ["logo", "link"])
def test_an_address_as_long_as_its_column_is_kept(field):
    role = _role()
    value = "https://example.org/"
    value += "a" * (URL_MAX_LENGTH - len(value))

    assert _apply_role_details(role, MultiDict({field: value})) == []
    assert getattr(role, field) == value


def test_one_bad_address_leaves_the_whole_role_as_it_was():
    role = _role()

    errors = _apply_role_details(
        role,
        MultiDict(
            {
                "description": "New text",
                "logo": "/new.png",
                "link": "javascript:alert(1)",
            }
        ),
    )

    assert errors
    assert (role.description, role.logo, role.link) == (
        "Text",
        "/logo.png",
        "https://example.org",
    )


def test_both_bad_addresses_are_reported():
    role = _role()

    errors = _apply_role_details(
        role, MultiDict({"logo": "javascript:a()", "link": "javascript:b()"})
    )

    assert len(errors) == 2
