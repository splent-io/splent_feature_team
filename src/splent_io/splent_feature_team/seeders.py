import os

from splent_framework.db import db
from splent_framework.seeders.BaseSeeder import BaseSeeder
from splent_framework.utils.text import slugify

from splent_io.splent_feature_team.models import Role, TeamMember

try:
    from splent_io.splent_feature_media.services import MediaService
except ImportError:
    MediaService = None


def _slug(value: str) -> str:
    return slugify(value)


def _seed_image(filename, title=""):
    if MediaService is None:
        return ""
    path = os.path.join(os.path.dirname(__file__), "seed_media", filename)
    item = MediaService().import_from_file(
        path, title=title, source_key="seed://team/" + filename
    )
    return item.url


# Section names must match the product's TEAM_GROUPS config, in page order.
ROLES = [
    "Faculty",
    "PhD & Master Students",
    "Active Collaborators",
    "Technical Staff",
    "Former Members & Collaborators",
]

# Members exported from diversolab.us.es, in display order within each section.
# "affiliation" is set only when the site shows one; the seeder falls back to
# "Universidad de Sevilla". "photo" names a file bundled in seed_media/.
MEMBERS = [
    {
        "name": "David Benavides",
        "position": "Full Professor",
        "email": "benavides@us.es",
        "link": "https://departamento.us.es/lsi/profesor/benavides-cuevas-david-felipe/",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.es/citations?user=2gPJKDIAAAAJ&hl=es",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-8449-3273"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/david-benavides-cuevas-9283a5246/",
            },
        ],
        "photo": "david-benavides.jpg",
        "role": "Faculty",
    },
    {
        "name": "José A Galindo",
        "position": "Associate Professor",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.es/citations?user=uxDrE_8AAAAJ&hl=es",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0001-9293-9784"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/jos%C3%A9-%C3%A1ngel-galindo-duarte-131b8322/",
            },
        ],
        "photo": "jose-a-galindo.jpg",
        "role": "Faculty",
    },
    {
        "name": "Pablo Neira",
        "position": "Associate Professor",
        "email": "pneira@us.es",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-4238-0385"},
        ],
        "photo": "pablo-neira.png",
        "role": "Faculty",
    },
    {
        "name": "F J. Domínguez-Mayo",
        "position": "Full Professor",
        "email": "fjdominguez@us.es",
        "link": "https://investigacion.us.es/sisius/sis_showpub.php?idpers=14147",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.com/citations?user=4X9Q5DvfAboC",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0003-3502-8858"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/francisco-jos%C3%A9-dom%C3%ADnguez-mayo-410803b/",
            },
        ],
        "photo": "f-j-dominguez-mayo.jpg",
        "role": "Faculty",
    },
    {
        "name": "Megha Bhushan",
        "position": "Postdoctoral Researcher",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.co.in/citations?user=deFlwLIAAAAJ&hl=en",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0003-4309-875X"},
        ],
        "photo": "megha-bhushan.jpg",
        "role": "Faculty",
    },
    {
        "name": "Miguel Olivero",
        "position": "Assistant Professor",
        "email": "molivero@us.es",
        "link": "https://idus.us.es/author-profiles/7155",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.es/citations?user=OxocuRUAAAAJ",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-6627-3699"},
        ],
        "photo": "miguel-olivero.jpg",
        "role": "Faculty",
    },
    {
        "name": "Antonio Manuel Guitérrez-Fernandez",
        "position": "Assistant Professor",
        "email": "antonio.gutierrez@jku.at",
        "link": "https://prisma.us.es/investigador/5770",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.es/citations?user=e6TzriYAAAAJ&hl=es",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-2669-5942"},
            {"label": "LinkedIn", "url": "https://www.linkedin.com/in/cefiro/"},
        ],
        "photo": "antonio-manuel-guiterrez-fernandez.webp",
        "role": "Faculty",
    },
    {
        "name": "Jesús Moreno León",
        "position": "Assistant Professor",
        "email": "jmorenol@us.es",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.com/citations?user=ADmHd7sAAAAJ&hl=es",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-3821-5707"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/morenoleonjesus/?originalSubdomain=es",
            },
        ],
        "photo": "jesus-moreno-leon.jpg",
        "role": "Faculty",
    },
    {
        "name": "Jorge García",
        "position": "Associate Professor",
        "email": "jorgarcia@us.es",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.es/citations?user=O719x-wAAAAJ",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-1300-4647"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/jorge-garcia-gutierrez-10296725/",
            },
        ],
        "photo": "jorge-garcia.jpg",
        "role": "Faculty",
    },
    {
        "name": "David Romero-Organvídez",
        "position": "Substitute Lecturer",
        "email": "drorganvidez@us.es",
        "link": "https://personal.us.es/drorganvidez/",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-8228-3483"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/davidromeroorganvidez/",
            },
        ],
        "photo": "david-romero-organvidez.jpg",
        "role": "Faculty",
    },
    {
        "name": "José A Zamudio",
        "position": "Ph.D. Student",
        "email": "jzamudio@us.es",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-5025-7424"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/joszamama/?_l=es_ES",
            },
        ],
        "photo": "jose-a-zamudio.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "José Manuel Sánchez Ruiz",
        "position": "Ph.D. Student",
        "email": "jsanchez7@us.es",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0009-0004-0436-5725"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/jos%C3%A9-manuel-s%C3%A1nchez-ruiz-b5315b227/?originalSubdomain=es",
            },
        ],
        "photo": "jose-manuel-sanchez-ruiz.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Antonio J Domínguez",
        "position": "Industrial PhD student candidate, working @datacrunch.io",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0003-1791-2471"},
            {"label": "LinkedIn", "url": "https://www.linkedin.com/in/antferdom/"},
        ],
        "photo": "antonio-j-dominguez.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Noelia López Durán",
        "position": "Ph.D. Student",
        "email": "nlopez1@us.es",
        "links": [
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/noelia-l%C3%B3pez-dur%C3%A1n-346380236/",
            },
        ],
        "photo": "noelia-lopez-duran.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Francisco Sebastián Benítez Ruis Díaz",
        "position": "M.Sc.",
        "email": "fbenitez1@us.es",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0009-0007-8840-4868"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/francisco-ben%C3%ADtez-ruis-d%C3%ADaz-85685b2b1/",
            },
        ],
        "photo": "francisco-sebastian-benitez-ruis-diaz.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Jesús Fernández Romero",
        "position": "Ph.D. Student",
        "photo": "jesus-fernandez-romero.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Asmaa Hasan Sbaih",
        "position": "Ph.D. Student",
        "photo": "asmaa-hasan-sbaih.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Pablo Ramos Berciano",
        "position": "Ph.D. Student",
        "photo": "pablo-ramos-berciano.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Daniel Molina Torres",
        "position": "Ph.D. Student",
        "email": "daniel.molinator@gmail.com",
        "links": [
            {"label": "LinkedIn", "url": "http://www.linkedin.com/in/danmoltor"},
        ],
        "photo": "daniel-molina-torres.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Esther Rocío Valladolid Ortíz",
        "position": "Master Student",
        "email": "estvalort@alum.us.es",
        "links": [
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/esther-roc%C3%ADo-valladolid-ort%C3%ADz-4502552b5/",
            },
        ],
        "photo": "esther-rocio-valladolid-ortiz.jpg",
        "role": "PhD & Master Students",
    },
    {
        "name": "Salvador Muñoz-Hermoso",
        "position": "Postdoctoral Researcher",
        "email": "samu31@dipusevilla.es",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-8130-7869"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/salvador-mu%C3%B1oz-hermoso-840a5678/",
            },
        ],
        "photo": "salvador-munoz-hermoso.jpg",
        "role": "Active Collaborators",
    },
    {
        "name": "Ana Eva Chacón-Luna",
        "position": "Postdoctoral Researcher",
        "affiliation": "Universidad Estatal de Milagro, Ecuador",
        "email": "achaconl1@unemi.edu.ec",
        "link": "https://www.unemi.edu.ec/index.php/team/ana-chacon-luna/",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.es/citations?user=0QcmQIYAAAAJ&hl=es",
            },
        ],
        "photo": "ana-eva-chacon-luna.jpg",
        "role": "Active Collaborators",
    },
    {
        "name": "Víctor Rea Sánchez",
        "position": "Postdoctoral Researcher",
        "affiliation": "Universidad Estatal de Milagro, Ecuador",
        "email": "vreas@unemi.edu.ec",
        "link": "https://www.unemi.edu.ec/index.php/team/victor-rea-sanchez/",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-9170-9407"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/v%C3%ADctor-hugo-rea-s%C3%A1nchez-05a6a125/?trk=public_profile_samename-profile&originalSubdomain=ec",
            },
        ],
        "photo": "victor-rea-sanchez.jpg",
        "role": "Active Collaborators",
    },
    {
        "name": "Víctor Ramírez de la Corte",
        "position": "Developer",
        "email": "me@virako.es",
        "links": [
            {"label": "LinkedIn", "url": "https://www.linkedin.com/in/virako/"},
        ],
        "photo": "victor-ramirez-de-la-corte.jpg",
        "role": "Technical Staff",
    },
    {
        "name": "Guillermo Ciria González",
        "position": "Developer",
        "email": "gciria@us.es",
        "photo": "guillermo-ciria-gonzalez.jpg",
        "role": "Technical Staff",
    },
    {
        "name": "Alberto Valenzuela Muñoz",
        "position": "Developer",
        "email": "albertovalen14@gmail.com",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0009-0002-8779-1273"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/alberto-valenzuela-mu%C3%B1oz-28b6553a5/",
            },
        ],
        "photo": "alberto-valenzuela-munoz.jpg",
        "role": "Technical Staff",
    },
    {
        "name": "Mario Rivas Becerra",
        "position": "Developer",
        "email": "mrivbec@gmail.com",
        "links": [
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/mario-rivas-becerra-b83587381/",
            },
        ],
        "photo": "mario-rivas-becerra.jpg",
        "role": "Technical Staff",
    },
    {
        "name": "Miguel Moreno Martín-Palomo",
        "position": "Developer",
        "email": "migmormar7@alum.us.es",
        "photo": "miguel-moreno-martin-palomo.png",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Javier Aponte",
        "position": "Developer",
        "email": "javapopoz@alum.us.es",
        "photo": "javier-aponte.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Antonio Germán Márquez Trujillo",
        "position": "Ph.D. Student",
        "email": "amtrujillo@us.es",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-7282-3386"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/antonio-germ%C3%A1n-m%C3%A1rquez-trujillo-0aaa63215/",
            },
        ],
        "photo": "antonio-german-marquez-trujillo.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Antonio Jiménez Ortega",
        "position": "Developer",
        "email": "ajimenez34@us.es",
        "links": [
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/antonio-jimenez-ortega-612284235/?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=android_app",
            },
        ],
        "photo": "antonio-jimenez-ortega.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Rafael Harana Mancilla",
        "position": "Developer",
        "email": "rafharman@alum.us.es",
        "links": [
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/rafael-harana-58aa66278/",
            },
        ],
        "photo": "rafael-harana-mancilla.png",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Isabel Mylonás",
        "position": "Developer",
        "email": "isamyloje@alum.us.es",
        "links": [
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/isabela-mylon%C3%A1s-ojeda-306ab51a6/",
            },
        ],
        "photo": "isabel-mylonas.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Julio Navarro Rodríguez",
        "position": "Developer",
        "email": "jnavarro17@us.es",
        "links": [
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/julio-navarro-rodriguez-427985233/?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=android_app",
            },
        ],
        "photo": "julio-navarro-rodriguez.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Pablo Pazo",
        "position": "Sysadmin",
        "email": "ppazo@us.es",
        "links": [
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/pablo-pazo-jim%C3%A9nez-947155155/",
            },
        ],
        "photo": "pablo-pazo.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Jose-Miguel Horcas",
        "position": "",
        "affiliation": "University of Malaga",
        "email": "horcas@uma.es",
        "link": "https://itis.uma.es/personal/jose-miguel-horcas-aguilera/",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.es/citations?user=BOtUSUwAAAAJ&hl=es",
            },
            {"label": "LinkedIn", "url": "https://www.linkedin.com/in/miguelijordan/"},
        ],
        "photo": "jose-miguel-horcas.webp",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Felipe Escalera González",
        "position": "",
        "affiliation": "University of Seville",
        "email": "fescalera@us.es",
        "links": [
            {"label": "ORCID", "url": "https://orcid.org/0000-0001-5512-4367"},
        ],
        "photo": "felipe-escalera-gonzalez.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Jorge Rodas-Silva",
        "position": "",
        "affiliation": "Universidad Estatal de Milagro, Ecuador",
        "email": "jrodass@unemi.edu.ec",
        "link": "https://www.unemi.edu.ec/index.php/team/jorge-rodas-silva/",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.com.ec/citations?user=4mRwvC0AAAAJ&hl=es",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0001-6526-7740"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/jrodasss/?originalSubdomain=ec",
            },
        ],
        "photo": "jorge-rodas-silva.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Jesennia Cárdenas-Cobo",
        "position": "",
        "affiliation": "Universidad Estatal de Milagro, Ecuador",
        "email": "vicerrectorado_academico@unemi.edu.ec",
        "link": "https://www.unemi.edu.ec/index.php/team/jesennia-cardenas-cobo/",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.es/citations?user=fGGrG4kAAAAJ&hl=es",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0001-8580-8743"},
        ],
        "photo": "jesennia-cardenas-cobo.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Cristian Vidal Silva",
        "position": "",
        "affiliation": "Universidad Católica del Norte, Chile",
        "email": "cvidal@utalca.cl",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.cl/citations?user=pePNm1IAAAAJ&hl=es",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-1600-3447"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/cristian-vidal-silva-1a44bb21/?originalSubdomain=cl",
            },
        ],
        "photo": "cristian-vidal-silva.jpg",
        "role": "Former Members & Collaborators",
    },
    {
        "name": "Mariuxi Vinueza-Morales",
        "position": "Ph.D. Student",
        "affiliation": "Universidad Estatal de Milagro, Ecuador",
        "link": "https://www.unemi.edu.ec/index.php/team/mariuxi-vinueza-morales/",
        "links": [
            {
                "label": "Google Scholar",
                "url": "https://scholar.google.com.ec/citations?user=qU5lBlAAAAAJ&hl=es",
            },
            {"label": "ORCID", "url": "https://orcid.org/0000-0002-6760-6061"},
            {
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/mariuxi-geovanna-vinueza-morales-2b050925/?originalSubdomain=ec",
            },
        ],
        "photo": "mariuxi-vinueza-morales.jpg",
        "role": "Former Members & Collaborators",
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
                affiliation=m.get("affiliation", "Universidad de Sevilla"),
                photo=_seed_image(m["photo"], title=m["name"])
                if m.get("photo")
                else "",
                email=m.get("email", ""),
                link=m.get("link", ""),
                links=m.get("links", []),
                order=i,
                published=True,
            )
            tm.roles = [roles[m["role"]]]
            objs.append(tm)
        self.seed(objs)
