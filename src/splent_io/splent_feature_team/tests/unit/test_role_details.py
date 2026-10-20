"""Unit tests for how the role forms apply the optional section details."""

from types import SimpleNamespace

from werkzeug.datastructures import MultiDict

from splent_io.splent_feature_team.routes import _apply_role_details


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
