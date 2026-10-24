"""How TEAM_CARD_EMAIL_ADDRESS is read from the environment."""

import pytest

from splent_io.splent_feature_team.config import inject_config


class _App:
    def __init__(self, **config):
        self.config = dict(config)


@pytest.mark.parametrize("value", ["true", "True ", "1", "yes"])
def test_a_true_value_shows_the_address(monkeypatch, value):
    monkeypatch.setenv("TEAM_CARD_EMAIL_ADDRESS", value)
    app = _App()

    inject_config(app)

    assert app.config["TEAM_CARD_EMAIL_ADDRESS"] is True


@pytest.mark.parametrize("value", ["false", "0", "no"])
def test_a_false_value_shows_the_word(monkeypatch, value):
    monkeypatch.setenv("TEAM_CARD_EMAIL_ADDRESS", value)
    app = _App(TEAM_CARD_EMAIL_ADDRESS=True)

    inject_config(app)

    assert app.config["TEAM_CARD_EMAIL_ADDRESS"] is False


@pytest.mark.parametrize("value", [None, "", "  "])
def test_unset_or_empty_shows_the_word(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("TEAM_CARD_EMAIL_ADDRESS", raising=False)
    else:
        monkeypatch.setenv("TEAM_CARD_EMAIL_ADDRESS", value)
    app = _App()

    inject_config(app)

    assert app.config["TEAM_CARD_EMAIL_ADDRESS"] is False


def test_unset_keeps_what_the_product_config_set(monkeypatch):
    monkeypatch.delenv("TEAM_CARD_EMAIL_ADDRESS", raising=False)
    app = _App(TEAM_CARD_EMAIL_ADDRESS=True)

    inject_config(app)

    assert app.config["TEAM_CARD_EMAIL_ADDRESS"] is True
