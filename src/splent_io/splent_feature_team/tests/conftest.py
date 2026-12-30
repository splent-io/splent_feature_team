import pytest

from splent_framework.fixtures.fixtures import *  # noqa: F401,F403


@pytest.fixture(autouse=True)
def site_in_english(request, monkeypatch):
    """The site speaks English, the language these tests assert, whatever the
    product they run in speaks. A test that reads another one asks for it."""
    if not {"test_app", "test_client", "test_client_module"} & set(
        request.fixturenames
    ):
        return
    config = request.getfixturevalue("test_app").config
    supported = list(config.get("BABEL_SUPPORTED_LOCALES") or ["en"])
    if "en" not in supported:
        monkeypatch.setitem(config, "BABEL_SUPPORTED_LOCALES", [*supported, "en"])
    monkeypatch.setitem(config, "BABEL_DEFAULT_LOCALE", "en")
