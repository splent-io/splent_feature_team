from __future__ import annotations

from splent_io.splent_feature_team.models import Role, TeamMember
from splent_framework.db import db
from splent_framework.repositories.BaseRepository import BaseRepository


class TeamRepository(BaseRepository):
    def __init__(self):
        super().__init__(TeamMember)

    def list_published(self) -> list[TeamMember]:
        return (
            TeamMember.query.filter_by(published=True)
            .order_by(TeamMember.order.asc(), TeamMember.name.asc())
            .all()
        )

    def get_by_slug(self, slug: str) -> TeamMember | None:
        return TeamMember.query.filter_by(slug=slug).first()

    def find_by_name(self, name: str) -> TeamMember | None:
        """The published member whose name matches, ignoring case and
        surrounding whitespace. Other features (events, for its speakers)
        use it to turn a plain name into a link to the profile."""
        name = (name or "").strip()
        if not name:
            return None
        return (
            TeamMember.query.filter(
                TeamMember.published.is_(True),
                db.func.lower(TeamMember.name) == name.lower(),
            )
            .order_by(TeamMember.order.asc())
            .first()
        )

    def roles(self) -> list[Role]:
        return Role.query.order_by(Role.order.asc(), Role.name.asc()).all()

    def roles_among(self, ids) -> list[Role]:
        return Role.query.filter(Role.id.in_(ids)).all()

    def get_role_or_404(self, role_id: int) -> Role:
        return db.get_or_404(Role, role_id)

    def grouped(self, include_empty: bool = False) -> dict[Role, list[TeamMember]]:
        """Published members grouped by role, roles ordered by ``Role.order``.

        A member holding several roles appears under each of them. Roles with no
        published members are skipped, unless ``include_empty`` keeps them with
        an empty list.
        """
        grouped: dict[Role, list[TeamMember]] = {}
        for role in self.roles():
            members = sorted(
                (m for m in role.members if m.published),
                key=lambda m: (m.order, m.name),
            )
            if members or include_empty:
                grouped[role] = members
        return grouped
