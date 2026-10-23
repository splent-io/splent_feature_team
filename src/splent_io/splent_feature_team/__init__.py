from flask_babel import lazy_gettext as _l
from splent_framework.blueprints.base_blueprint import create_blueprint
from splent_framework.nav.menu_registry import register_menu_item
from splent_framework.nav.nav_registry import register_nav_item
from splent_framework.services.service_locator import register_service

from splent_io.splent_feature_team.services import TeamService

team_bp = create_blueprint(__name__)


def init_feature(app):
    from splent_framework.assets.asset_registry import register_asset

    # Team is managed through its OWN custom admin screens (see routes.py and
    # hooks.py) — the WordPress-plugin pattern — instead of the generic admin
    # resource, so it does not call register_admin_resource.
    register_service(app, "TeamService", TeamService)
    register_nav_item(key="team", label="Team", href="/team", order=40)
    register_menus()
    # Public team-member detail stylesheet (token-driven; styled by the skin).
    register_asset(
        "css", "team.assets", order=100, subfolder="css", filename="team.css"
    )


def register_menus():
    """The team's entries in the application shell's sidebar.

    The page for everyone in the site section, and the panel's screens in
    the admin section, shown to the accounts role_required lets into them.
    hooks.py still draws the panel link in layout.authenticated_sidebar for
    a shell that fills its sidebar from hooks, until the next minor.
    """
    register_menu_item(
        "team",
        _l("Team"),
        endpoint="team.index",
        icon="users",
        section="site",
        order=50,
        match=("team.index", "team.detail"),
    )
    register_menu_item(
        "team_admin",
        _l("Team"),
        endpoint="team.admin_index",
        icon="user-check",
        section="admin",
        order=70,
        match="team.admin",
    )


def inject_context_vars(app):
    return {}
