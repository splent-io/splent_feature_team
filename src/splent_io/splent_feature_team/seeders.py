from splent_framework.db import db
from splent_framework.seeders.BaseSeeder import BaseSeeder
from splent_framework.utils.text import slugify

from splent_io.splent_feature_team.models import Role, TeamMember


def _slug(value: str) -> str:
    return slugify(value)


# A sample team, so a new product's /team shows what the page does. A
# product seeds its own people with a seeder of its own that replaces this
# one (see the README).
ROLES = ["Faculty", "Students", "Former members"]

MEMBERS = [
    {
        "name": "Ada Example",
        "position": "Professor",
        "affiliation": "Example University",
        "email": "ada@example.org",
        "link": "https://example.org/people/ada",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0000-0000-0000"},
            {"label": "Website", "url": "https://example.org/ada"},
        ],
        "role": "Faculty",
    },
    {
        "name": "Alan Sample",
        "position": "Lecturer",
        "role": "Faculty",
    },
    {
        "name": "José Ejemplo",
        "position": "PhD student",
        "email": "jose@example.org",
        "role": "Students",
    },
    {
        "name": "Grace Placeholder",
        "position": "Former postdoc",
        "affiliation": "Another University",
        "role": "Former members",
    },
]


class TeamSeeder(BaseSeeder):
    def run(self):
        roles = {}
        for i, name in enumerate(ROLES, start=1):
            role = Role(name=name, slug=_slug(name), order=i)
            db.session.add(role)
            roles[name] = role
        db.session.flush()

        objs = []
        for i, m in enumerate(MEMBERS, start=1):
            tm = TeamMember(
                name=m["name"],
                slug=_slug(m["name"]),
                position=m.get("position", ""),
                affiliation=m.get("affiliation", ""),
                email=m.get("email", ""),
                link=m.get("link", ""),
                links=m.get("links", []),
                order=i,
                published=True,
            )
            tm.roles = [roles[m["role"]]]
            objs.append(tm)
        self.seed(objs)
