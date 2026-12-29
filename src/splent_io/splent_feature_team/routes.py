from types import SimpleNamespace
from urllib.parse import urlsplit

from flask import (
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_babel import gettext as _

from splent_io.splent_feature_team import team_bp
from splent_io.splent_feature_team.models import Role, TeamMember
from splent_framework.admin import Panel
from splent_framework.content import public_or_preview, unique_slug
from splent_framework.decorators.decorators import role_required
from splent_framework.db import db
from splent_framework.roles import PANEL_ROLES
from splent_framework.services.service_locator import service_proxy
from splent_framework.utils.form_helpers import form_int


team_service = service_proxy("TeamService")


# =====================================================================
# PUBLIC
# =====================================================================
@team_bp.route("/team", methods=["GET"])
def index():
    groups = team_service.grouped(
        include_empty=current_app.config.get("TEAM_SHOW_EMPTY_ROLES", False)
    )
    return render_template("team/list.html", groups=groups)


@team_bp.route("/team/<slug>", methods=["GET"])
def detail(slug):
    member = team_service.get_by_slug(slug)
    # A member who is not published stays off the public site, as on the
    # list. The accounts that open the panel's team screens still open the
    # profile to check it, told that the public does not see it. Asking with
    # the admin endpoint makes the preview follow an access policy another
    # feature registers for those screens, and the slug in view_args lets
    # that policy decide for each member. The notice is flashed for the
    # shell to show, so it stays when a product overrides the template.
    public_or_preview(
        member,
        member is not None and member.published,
        endpoint="team.admin_index",
        view_args={"slug": slug},
        notice=_("This member is not published and is not visible to the public."),
        roles=PANEL_ROLES,
    )
    return render_template("team/detail.html", member=member)


# =====================================================================
# Helpers
# =====================================================================
#: The width of the Role.logo and Role.link columns, and of the
#: TeamMember.photo and TeamMember.link ones.
URL_MAX_LENGTH = 512


def _url_error(field, value):
    """Why ``value`` cannot be stored as ``field``, or None.

    ``field`` is the role's ``logo`` or ``link`` or the member's ``photo``
    or ``link``. A website (``link``) must be an http or https address with
    a host. An image (``logo``, ``photo``) may also be a path on this site,
    which is what the media library hands out (/static/uploads/...).
    Anything else, a javascript: or data: address among them, would end up
    in an href or a src of the public page. A value longer than the column
    is refused rather than cut, since a cut address points somewhere else.
    """
    if not value:
        return None
    image = field in ("logo", "photo")
    if len(value) > URL_MAX_LENGTH:
        if field == "logo":
            return _(
                "The logo address can be at most %(max)d characters long.",
                max=URL_MAX_LENGTH,
            )
        return _(
            "The website address can be at most %(max)d characters long.",
            max=URL_MAX_LENGTH,
        )
    if _is_web_address(value) or (image and _is_site_path(value)):
        return None
    if field == "logo":
        return _(
            "The logo must be an address that starts with http:// or https://, "
            "or a path on this site that starts with /."
        )
    if field == "photo":
        return _(
            "The photo must be an address that starts with http:// or https://, "
            "or a path on this site that starts with /."
        )
    return _("The website must be an address that starts with http:// or https://.")


def _has_control_characters(value):
    return any(ord(char) < 32 or ord(char) == 127 for char in value)


def _is_web_address(value):
    if _has_control_characters(value):
        return False
    try:
        parts = urlsplit(value)
    except ValueError:  # an unclosed [ in the host, say
        return False
    return parts.scheme.lower() in ("http", "https") and bool(parts.netloc)


def _is_site_path(value):
    # "//host/x" and "/\host/x" leave the site in a browser, so they are
    # not paths on it.
    return (
        value.startswith("/")
        and not value.startswith("//")
        and "\\" not in value
        and not _has_control_characters(value)
    )


def _apply_role_details(role, form):
    """Copy the optional section details the form carries onto ``role``.

    Only the fields present in the form change. The quick edit on the roles
    list posts the name and the order alone, and must not wipe a description
    or a logo set on the full form. The logo picker posts nothing when none
    of its options is checked, which happens for a logo a seeder set from
    outside the media library, so that logo is kept as well.

    Returns the problems found with the logo and the website, as messages
    for the form. When there is any, ``role`` is left as it was, so a
    rejected form changes nothing.
    """
    values = {
        field: (form.get(field) or "").strip()
        for field in ("description", "logo", "link")
        if field in form
    }
    errors = []
    for field in ("logo", "link"):
        error = _url_error(field, values.get(field, ""))
        if error:
            errors.append(error)
    if errors:
        return errors
    for field, value in values.items():
        setattr(role, field, value)
    return []


def _submitted_role(role, form):
    """What the admin typed into the role form, for showing it again.

    A field the form did not post keeps the role's stored value.
    """
    values = {
        field: getattr(role, field)
        for field in ("name", "order", "description", "logo", "link")
    }
    values.update(
        {field: (form.get(field) or "").strip() for field in values if field in form}
    )
    return SimpleNamespace(id=role.id, **values)


def _images():
    """Image-only media items offered in the logo picker."""
    return [m for m in service_proxy("MediaService").list_recent() if m.is_image]


# =====================================================================
# ADMIN — members
# =====================================================================
def _links(text):
    """The profile links typed one per line, as Label|https://url."""
    links = []
    for line in text.splitlines():
        label, bar, url = line.strip().partition("|")
        if bar:
            links.append({"label": label.strip(), "url": url.strip()})
        elif label:
            links.append({"label": "Link", "url": label})
    return links


class MemberPanel(Panel):
    """The members, whose form also carries their roles and their links."""

    def read(self, form):
        """The photo, the website and every profile link end up in a src or
        an href of the public pages, so they pass the checks the role's logo
        and website pass."""
        values, errors = super().read(form)
        ids = form.getlist("roles", type=int)
        values["roles"] = Role.query.filter(Role.id.in_(ids)).all() if ids else []
        values["links"] = _links(form.get("links") or "")
        for field in ("photo", "link"):
            address = values.get(field) or ""
            error = len(address) <= URL_MAX_LENGTH and _url_error(field, address)
            if error:
                errors.append(error)
        if any(not _is_web_address(link["url"]) for link in values["links"]):
            errors.append(
                _("Each link must be an address that starts with http:// or https://.")
            )
        return values, errors


panel = MemberPanel(team_bp, TeamMember, item="member", title="name")
admin = team_bp.group("/admin/team", role_required(*PANEL_ROLES))


@admin.get("")
def admin_index():
    roles = team_service.roles()
    return panel.index(
        groups={r: sorted(r.members, key=lambda m: (m.order, m.name)) for r in roles},
        unassigned=[member for member in panel.items() if not member.roles],
        roles=roles,
    )


@admin.route("/new", methods=["GET", "POST"])
def admin_new():
    return panel.new(roles=team_service.roles())


@admin.route("/<int:member_id>/edit", methods=["GET", "POST"])
def admin_edit(member_id):
    return panel.edit(member_id, roles=team_service.roles())


@admin.post("/<int:member_id>/delete")
def admin_delete(member_id):
    return panel.delete(member_id)


# =====================================================================
# ADMIN — roles
# =====================================================================
@admin.route("/roles", methods=["GET", "POST"])
def admin_roles():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        if name:
            role = Role(
                name=name,
                slug=unique_slug(Role, name, fallback="member"),
                order=form_int(request.form, "order"),
            )
            errors = _apply_role_details(role, request.form)
            if errors:
                for error in errors:
                    flash(error, "danger")
                return redirect(url_for("team.admin_roles"))
            db.session.add(role)
            db.session.commit()
            flash(_("Added %(name)s.", name=name), "success")
        return redirect(url_for("team.admin_roles"))
    return render_template("team/admin/roles.html", roles=team_service.roles())


@admin.route("/roles/<int:role_id>/edit", methods=["GET", "POST"])
def admin_role_edit(role_id):
    role = Role.query.get_or_404(role_id)
    if request.method == "GET":
        # The full form: the list edits name and order inline, this page
        # adds the description, the logo and the website of the section.
        return render_template("team/admin/role_form.html", role=role, media=_images())
    name = (request.form.get("name") or "").strip()
    if name:
        # The details first: a rejected logo or website leaves the whole
        # role as it was, and the form comes back with what was typed.
        errors = _apply_role_details(role, request.form)
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "team/admin/role_form.html",
                role=role,
                submitted=_submitted_role(role, request.form),
                media=_images(),
            )
        role.name = name
        role.order = form_int(request.form, "order", default=role.order or 0)
        db.session.commit()
        flash(_("Role updated."), "success")
    return redirect(url_for("team.admin_roles"))


@admin.post("/roles/<int:role_id>/delete")
def admin_role_delete(role_id):
    role = Role.query.get_or_404(role_id)
    name = role.name
    db.session.delete(role)  # cascade clears the pivot rows
    db.session.commit()
    flash(_("Removed %(name)s.", name=name), "success")
    return redirect(url_for("team.admin_roles"))
