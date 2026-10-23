"""
team feature configuration.

Injects environment variables into Flask app.config.
Add your feature's env vars here so the framework can track them.

To regenerate from source code: splent feature:inject-config splent_feature_team
"""

import os


def inject_config(app):
    # Whether /team lists a role with nobody published under it. Off, the
    # page only lists the roles that have people. A product whose roles
    # stand for organisations turns it on, so each one keeps its heading,
    # logo and description. An unset or empty value keeps it off, and a
    # value the product's own config.py already set is kept unless the
    # environment says otherwise.
    show_empty = os.getenv("TEAM_SHOW_EMPTY_ROLES", "").strip().lower()
    if show_empty:
        app.config["TEAM_SHOW_EMPTY_ROLES"] = show_empty in ("1", "true", "yes")
    else:
        app.config.setdefault("TEAM_SHOW_EMPTY_ROLES", False)
