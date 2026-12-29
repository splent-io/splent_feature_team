from flask import request, url_for
from flask_babel import gettext as _

from splent_framework.decorators.decorators import has_role
from splent_framework.hooks.template_hooks import register_template_hook
from splent_framework.roles import PANEL_ROLES


def team_admin_link():
    """Sidebar entry for the Team management screen (the WP-plugin pattern).

    The menu registry has it too, as team_admin (see register_menus). This
    hook stays for one minor, for the shells that still fill their sidebar
    from layout.authenticated_sidebar; a shell draws one or the other.
    """
    if not has_role(*PANEL_ROLES):
        return ""
    active = (
        "active"
        if request.endpoint and request.endpoint.startswith("team.admin")
        else ""
    )
    return (
        f'<li class="sidebar-item {active}">'
        f'<a class="sidebar-link" href="{url_for("team.admin_index")}">'
        '<i class="align-middle" data-feather="users"></i> '
        f'<span class="align-middle">{_("Team")}</span>'
        "</a>"
        "</li>"
    )


register_template_hook("layout.authenticated_sidebar", team_admin_link)
