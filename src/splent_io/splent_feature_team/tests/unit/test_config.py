"""How TEAM_SHOW_EMPTY_ROLES is read from the environment."""

import pytest

from splent_io.splent_feature_team.config import inject_config


class _App:
    def __init__(self, **config):
        self.config = dict(config)


@pytest.mark.parametrize("value", ["true", "True ", "1", "yes"])
def test_a_true_value_lists_empty_roles(monkeypatch, value):
    monkeypatch.setenv("TEAM_SHOW_EMPTY_ROLES", value)
    app = _App()

    inject_config(app)

    assert app.config["TEAM_SHOW_EMPTY_ROLES"] is True


@pytest.mark.parametrize("value", ["false", "0", "no"])
def test_a_false_value_leaves_them_out(monkeypatch, value):
    monkeypatch.setenv("TEAM_SHOW_EMPTY_ROLES", value)
    app = _App(TEAM_SHOW_EMPTY_ROLES=True)

    inject_config(app)

    assert app.config["TEAM_SHOW_EMPTY_ROLES"] is False


@pytest.mark.parametrize("value", [None, "", "  "])
def test_unset_or_empty_leaves_them_out(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("TEAM_SHOW_EMPTY_ROLES", raising=False)
    else:
        monkeypatch.setenv("TEAM_SHOW_EMPTY_ROLES", value)
    app = _App()

    inject_config(app)

    assert app.config["TEAM_SHOW_EMPTY_ROLES"] is False


def test_unset_keeps_what_the_product_config_set(monkeypatch):
    monkeypatch.delenv("TEAM_SHOW_EMPTY_ROLES", raising=False)
    app = _App(TEAM_SHOW_EMPTY_ROLES=True)

    inject_config(app)

    assert app.config["TEAM_SHOW_EMPTY_ROLES"] is True
