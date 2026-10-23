from types import SimpleNamespace
from urllib.parse import urlsplit

from flask import (
    abort,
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
from splent_framework.decorators.decorators import has_role, role_required
from splent_framework.db import db
from splent_framework.services.service_locator import service_proxy
from splent_framework.utils.text import slugify

# Only the panel's accounts manage this content (as in settings and theme).
PANEL_ROLES = ("admin",)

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
    if member is None or not (
        member.published
        or has_role(*PANEL_ROLES, endpoint="team.admin_index", view_args={"slug": slug})
    ):
        abort(404)
    if not member.published:
        flash(
            _("This member is not published and is not visible to the public."),
            "warning",
        )
    return render_template("team/detail.html", member=member)


# =====================================================================
# Helpers
# =====================================================================
def _slugify(value):
    return slugify(value) or "item"


def _unique_slug(model, value, exclude_id=None):
    base = _slugify(value)
    slug, i = base, 2
    while True:
        q = model.query.filter_by(slug=slug)
        if exclude_id:
            q = q.filter(model.id != exclude_id)
        if not q.first():
            return slug
        slug, i = f"{base}-{i}", i + 1


def _member_form_to_data(form):
    """The member fields the form carries, read from it.

    The form has no field for the member's website, so ``link`` is only
    set when one is posted. Setting it from a missing field would wipe the
    website a seeder or an import gave the member on every edit.
    """
    links = []
    for line in (form.get("links") or "").splitlines():
        line = line.strip()
        if not line:
            continue
        if "|" in line:
            label, url = line.split("|", 1)
            links.append({"label": label.strip(), "url": url.strip()})
        else:
            links.append({"label": "Link", "url": line})
    data = {
        "name": (form.get("name") or "").strip(),
        "position": (form.get("position") or "").strip(),
        "affiliation": (form.get("affiliation") or "").strip(),
        "email": (form.get("email") or "").strip(),
        "photo": (form.get("photo") or "").strip(),
        "bio": (form.get("bio") or "").strip(),
        "links": links,
        "order": int(form.get("order") or 0),
        "published": "published" in form,
    }
    if "link" in form:
        data["link"] = (form.get("link") or "").strip()
    return data


def _member_errors(data):
    """Why the member in ``data`` cannot be stored, as messages for the form.

    The photo, the website and every profile link end up in a src or an
    href of the public pages, so they pass the checks the role's logo and
    website pass: the photo may be an http or https address or a path on
    this site, the website and the links an http or https address.
    """
    errors = [
        error
        for error in (
            _url_error(field, data.get(field, "")) for field in ("photo", "link")
        )
        if error
    ]
    if any(not _is_web_address(link["url"]) for link in data["links"]):
        errors.append(
            _("Each link must be an address that starts with http:// or https://.")
        )
    return errors


def _submitted_member(data, form):
    """What the admin typed, for the form shown again after a refusal."""
    ids = [int(x) for x in form.getlist("roles") if x]
    return SimpleNamespace(
        **data, roles=Role.query.filter(Role.id.in_(ids)).all() if ids else []
    )


def _apply_roles(member, form):
    ids = [int(x) for x in form.getlist("roles") if x]
    member.roles = Role.query.filter(Role.id.in_(ids)).all() if ids else []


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
        if field == "photo":
            return _(
                "The photo address can be at most %(max)d characters long.",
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
@team_bp.route("/admin/team", methods=["GET"])
@role_required(*PANEL_ROLES)
def admin_index():
    roles = team_service.roles()
    groups = {
        role: sorted(role.members, key=lambda m: (m.order, m.name)) for role in roles
    }
    unassigned = [
        m
        for m in TeamMember.query.order_by(
            TeamMember.order.asc(), TeamMember.name.asc()
        ).all()
        if not m.roles
    ]
    return render_template(
        "team/admin/list.html", groups=groups, unassigned=unassigned, roles=roles
    )


def _member_form_again(member, data, errors):
    """The member form once more, with the errors and what was typed."""
    for error in errors:
        flash(error, "danger")
    return render_template(
        "team/admin/form.html",
        member=member,
        submitted=_submitted_member(data, request.form),
        roles=team_service.roles(),
    )


@team_bp.route("/admin/team/new", methods=["GET", "POST"])
@role_required(*PANEL_ROLES)
def admin_new():
    if request.method == "POST":
        data = _member_form_to_data(request.form)
        if not data["name"]:
            flash("Name is required.", "danger")
            return redirect(url_for("team.admin_new"))
        errors = _member_errors(data)
        if errors:
            return _member_form_again(None, data, errors)
        data["slug"] = _unique_slug(TeamMember, data["name"])
        member = TeamMember(**data)
        _apply_roles(member, request.form)
        db.session.add(member)
        db.session.commit()
        flash(f"Added {member.name}.", "success")
        return redirect(url_for("team.admin_index"))
    return render_template(
        "team/admin/form.html", member=None, roles=team_service.roles()
    )


@team_bp.route("/admin/team/<int:member_id>/edit", methods=["GET", "POST"])
@role_required(*PANEL_ROLES)
def admin_edit(member_id):
    member = TeamMember.query.get_or_404(member_id)
    if request.method == "POST":
        data = _member_form_to_data(request.form)
        if not data["name"]:
            flash("Name is required.", "danger")
            return redirect(url_for("team.admin_edit", member_id=member_id))
        errors = _member_errors(data)
        if errors:
            # Nothing is changed, and the form comes back with what was
            # typed, so fixing the one address is all that is left to do.
            return _member_form_again(member, data, errors)
        if data["name"] != member.name:
            data["slug"] = _unique_slug(TeamMember, data["name"], exclude_id=member.id)
        for key, value in data.items():
            setattr(member, key, value)
        _apply_roles(member, request.form)
        db.session.commit()
        flash(f"Updated {member.name}.", "success")
        return redirect(url_for("team.admin_index"))
    return render_template(
        "team/admin/form.html", member=member, roles=team_service.roles()
    )


@team_bp.route("/admin/team/<int:member_id>/delete", methods=["POST"])
@role_required(*PANEL_ROLES)
def admin_delete(member_id):
    member = TeamMember.query.get_or_404(member_id)
    name = member.name
    db.session.delete(member)
    db.session.commit()
    flash(f"Removed {name}.", "success")
    return redirect(url_for("team.admin_index"))


# =====================================================================
# ADMIN — roles
# =====================================================================
@team_bp.route("/admin/team/roles", methods=["GET", "POST"])
@role_required(*PANEL_ROLES)
def admin_roles():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        if name:
            role = Role(
                name=name,
                slug=_unique_slug(Role, name),
                order=int(request.form.get("order") or 0),
            )
            errors = _apply_role_details(role, request.form)
            if errors:
                for error in errors:
                    flash(error, "danger")
                return redirect(url_for("team.admin_roles"))
            db.session.add(role)
            db.session.commit()
            flash(f"Created role “{name}”.", "success")
        return redirect(url_for("team.admin_roles"))
    return render_template("team/admin/roles.html", roles=team_service.roles())


@team_bp.route("/admin/team/roles/<int:role_id>/edit", methods=["GET", "POST"])
@role_required(*PANEL_ROLES)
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
        role.order = int(request.form.get("order") or role.order or 0)
        db.session.commit()
        flash("Role updated.", "success")
    return redirect(url_for("team.admin_roles"))


@team_bp.route("/admin/team/roles/<int:role_id>/delete", methods=["POST"])
@role_required(*PANEL_ROLES)
def admin_role_delete(role_id):
    role = Role.query.get_or_404(role_id)
    name = role.name
    db.session.delete(role)  # cascade clears the pivot rows
    db.session.commit()
    flash(f"Removed role “{name}”.", "success")
    return redirect(url_for("team.admin_roles"))
