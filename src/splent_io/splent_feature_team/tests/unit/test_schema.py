"""[tool.splent.config_schema] says what config.py says.

The schema is what product:validate checks a product's value against and
what the framework resolves at boot, so every key of [tool.splent.config]
is in it and its defaults are the ones inject_config falls back to.
"""

import tomllib
from pathlib import Path

import pytest
from flask import Flask

from splent_io.splent_feature_team.config import inject_config

schema = pytest.importorskip("splent_framework.params.schema")

PYPROJECT = Path(__file__).resolve().parents[5] / "pyproject.toml"


@pytest.fixture
def data():
    if not PYPROJECT.is_file():
        pytest.skip("an installed package ships no pyproject.toml")
    with open(PYPROJECT, "rb") as handle:
        return tomllib.load(handle)


@pytest.fixture
def declared(data):
    return schema.read_pyproject("splent_feature_team", data)


def test_the_schema_can_be_used(declared):
    assert declared.errors == []


def test_every_setting_is_declared(declared, data):
    assert set(declared.params) == set(data["tool"]["splent"]["config"])


def test_the_defaults_are_the_ones_inject_config_keeps(declared, monkeypatch):
    for key in declared.params:
        monkeypatch.delenv(key, raising=False)
    app = Flask(__name__)
    inject_config(app)
    for key, param in declared.params.items():
        assert param.default == app.config[key], key


def test_a_value_that_is_not_a_bool_is_refused(declared):
    with pytest.raises(schema.ParamError, match="got 'sometimes'"):
        declared.params["TEAM_SHOW_EMPTY_ROLES"].convert("sometimes")
