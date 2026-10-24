"""
team feature configuration.

Injects environment variables into Flask app.config.
Add your feature's env vars here so the framework can track them.

[tool.splent.config_schema] in pyproject.toml declares each one's type. A
framework that reads it (1.22.0 and later) resolves them itself right after
inject_config, so a value that is not true or false stops the start there
instead of keeping the default below. An older one leaves them to this
module.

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

    # What a member's card on /team calls the member's address: the word
    # "Email", which keeps the card's row of links short, or the address
    # itself, for a product whose cards have the room and whose readers
    # want to copy it. An unset or empty value keeps the word, and a value
    # the product's own config.py already set is kept unless the
    # environment says otherwise.
    email_address = os.getenv("TEAM_CARD_EMAIL_ADDRESS", "").strip().lower()
    if email_address:
        app.config["TEAM_CARD_EMAIL_ADDRESS"] = email_address in ("1", "true", "yes")
    else:
        app.config.setdefault("TEAM_CARD_EMAIL_ADDRESS", False)
