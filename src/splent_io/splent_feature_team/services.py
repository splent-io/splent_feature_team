from splent_io.splent_feature_team.models import Role
from splent_io.splent_feature_team.repositories import TeamRepository
from splent_framework.content import unique_slug
from splent_framework.db import db
from splent_framework.services.BaseService import BaseService


class TeamService(BaseService):
    def __init__(self):
        super().__init__(TeamRepository())

    def grouped(self, include_empty=False):
        return self.repository.grouped(include_empty=include_empty)

    def get_by_slug(self, slug):
        return self.repository.get_by_slug(slug)

    def find_by_name(self, name):
        return self.repository.find_by_name(name)

    def roles(self):
        return self.repository.roles()

    def roles_among(self, ids):
        return self.repository.roles_among(ids) if ids else []

    def get_role_or_404(self, role_id):
        return self.repository.get_role_or_404(role_id)

    def everyone_by_role(self, roles):
        """``{role: members}`` in display order, the unpublished included."""
        return {
            role: sorted(role.members, key=lambda member: (member.order, member.name))
            for role in roles
        }

    def new_role(self, name, order):
        """A role with a slug of its own, for ``add_role`` to save."""
        return Role(
            name=name, slug=unique_slug(Role, name, fallback="member"), order=order
        )

    def add_role(self, role):
        db.session.add(role)
        db.session.commit()

    def update_role(self, role, name, order):
        role.name = name
        role.order = order
        db.session.commit()

    def delete_role(self, role):
        db.session.delete(role)  # cascade clears the pivot rows
        db.session.commit()
