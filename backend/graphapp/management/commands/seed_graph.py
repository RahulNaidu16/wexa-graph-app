"""
Seeds CognoDB with a realistic (if illustrative) campus-placement and
alumni-referral network: colleges, students, alumni, companies, roles,
skills, and the relationships between them -- including a KNOWS network
between alumni that the referral-path-finder traverses.

Run with:
    python manage.py seed_graph            # add data (safe to re-run, uses MERGE)
    python manage.py seed_graph --reset     # wipe the whole graph first
"""
from django.core.management.base import BaseCommand

from graphapp.db import get_session

COLLEGES = [
    {"id": "col_gmr", "name": "GMR Institute of Technology, Rajam"},
    {"id": "col_jntuk", "name": "JNTU Kakinada"},
    {"id": "col_auce", "name": "Andhra University College of Engineering"},
    {"id": "col_vnr", "name": "VNR VJIET, Hyderabad"},
]

SKILLS = [
    "Python", "Django", "Django REST Framework", "React", "JavaScript", "Java",
    "Data Structures & Algorithms", "MySQL", "SQL", "REST APIs",
    "JWT Authentication", "Git", "AWS", "System Design", "Communication",
    "Quantitative Aptitude", "GenAI & Prompt Engineering", "Node.js",
    "TypeScript", "Docker",
]

COMPANIES = [
    {"id": "co_cognizant", "name": "Cognizant", "industry": "IT Services"},
    {"id": "co_tcs", "name": "TCS", "industry": "IT Services"},
    {"id": "co_accenture", "name": "Accenture", "industry": "IT Services & Consulting"},
    {"id": "co_infosys", "name": "Infosys", "industry": "IT Services"},
    {"id": "co_wipro", "name": "Wipro", "industry": "IT Services"},
    {"id": "co_amazon", "name": "Amazon", "industry": "E-commerce & Cloud"},
    {"id": "co_microsoft", "name": "Microsoft", "industry": "Software"},
    {"id": "co_deloitte", "name": "Deloitte", "industry": "Consulting"},
]

ROLES = [
    {"id": "role_genc", "title": "GenC (SDE Trainee)", "level": "Entry", "company": "co_cognizant",
     "skills": ["Python", "SQL", "Communication", "Quantitative Aptitude", "GenAI & Prompt Engineering"]},
    {"id": "role_genc_elevate", "title": "GenC Elevate", "level": "Entry", "company": "co_cognizant",
     "skills": ["Java", "Data Structures & Algorithms", "SQL", "Communication"]},
    {"id": "role_tcs_ninja", "title": "NQT Ninja Developer", "level": "Entry", "company": "co_tcs",
     "skills": ["Java", "Data Structures & Algorithms", "SQL", "Quantitative Aptitude"]},
    {"id": "role_tcs_digital", "title": "NQT Digital", "level": "Entry", "company": "co_tcs",
     "skills": ["Python", "React", "REST APIs", "System Design"]},
    {"id": "role_accenture_ase", "title": "Associate Software Engineer (ASE)", "level": "Entry", "company": "co_accenture",
     "skills": ["Java", "SQL", "Git", "Communication"]},
    {"id": "role_infosys_se", "title": "Systems Engineer", "level": "Entry", "company": "co_infosys",
     "skills": ["Java", "SQL", "Data Structures & Algorithms"]},
    {"id": "role_wipro_pe", "title": "Project Engineer", "level": "Entry", "company": "co_wipro",
     "skills": ["Python", "SQL", "Communication"]},
    {"id": "role_amazon_sde_intern", "title": "SDE Intern", "level": "Internship", "company": "co_amazon",
     "skills": ["Data Structures & Algorithms", "Java", "System Design", "AWS"]},
    {"id": "role_ms_swe_intern", "title": "SWE Intern", "level": "Internship", "company": "co_microsoft",
     "skills": ["Data Structures & Algorithms", "TypeScript", "React", "System Design"]},
    {"id": "role_deloitte_analyst", "title": "Analyst - Technology", "level": "Entry", "company": "co_deloitte",
     "skills": ["SQL", "Python", "Communication"]},
]

STUDENTS = [
    {"id": "st_rahul", "name": "Rahul Naidu", "branch": "CSE", "year": 4, "cgpa": 8.5,
     "college": "col_gmr",
     "skills": ["Python", "Django", "Django REST Framework", "React", "Java",
                "Data Structures & Algorithms", "MySQL", "REST APIs", "JWT Authentication", "Git"]},
    {"id": "st_priya", "name": "Priya Kumari", "branch": "CSE", "year": 4, "cgpa": 8.9,
     "college": "col_gmr", "skills": ["Java", "Data Structures & Algorithms", "SQL", "Git"]},
    {"id": "st_arjun", "name": "Arjun Varma", "branch": "IT", "year": 4, "cgpa": 7.8,
     "college": "col_gmr", "skills": ["Python", "SQL", "Communication", "Quantitative Aptitude"]},
    {"id": "st_sneha", "name": "Sneha Reddy", "branch": "CSE", "year": 3, "cgpa": 9.1,
     "college": "col_gmr", "skills": ["React", "TypeScript", "Node.js", "REST APIs"]},
    {"id": "st_kiran", "name": "Kiran Babu", "branch": "ECE", "year": 4, "cgpa": 7.5,
     "college": "col_gmr", "skills": ["Java", "SQL", "Communication"]},
    {"id": "st_divya", "name": "Divya Sri", "branch": "CSE", "year": 4, "cgpa": 8.2,
     "college": "col_jntuk", "skills": ["Python", "Django", "MySQL", "Git"]},
    {"id": "st_manoj", "name": "Manoj Kumar", "branch": "CSE", "year": 4, "cgpa": 7.9,
     "college": "col_auce", "skills": ["Java", "Data Structures & Algorithms", "System Design"]},
    {"id": "st_lakshmi", "name": "Lakshmi Narayana", "branch": "IT", "year": 3, "cgpa": 8.6,
     "college": "col_vnr", "skills": ["Python", "AWS", "Docker", "REST APIs"]},
]

# Each alumnus: id, name, grad_year, current_role (free text), college, company,
# skills, can_refer (list of role ids), knows (list of alumni ids they know).
ALUMNI = [
    {"id": "al_venkat", "name": "Venkat Rao", "grad_year": 2022, "current_role": "SDE-1",
     "college": "col_gmr", "company": "co_cognizant",
     "skills": ["Python", "SQL", "Communication", "Django"],
     "can_refer": ["role_genc", "role_genc_elevate"]},
    {"id": "al_meena", "name": "Meena Iyer", "grad_year": 2021, "current_role": "Senior Developer",
     "college": "col_gmr", "company": "co_cognizant",
     "skills": ["Java", "Data Structures & Algorithms", "SQL"],
     "can_refer": ["role_genc_elevate"]},
    {"id": "al_suresh", "name": "Suresh Chandra", "grad_year": 2020, "current_role": "Tech Lead",
     "college": "col_jntuk", "company": "co_tcs",
     "skills": ["Java", "Data Structures & Algorithms", "Quantitative Aptitude"],
     "can_refer": ["role_tcs_ninja"]},
    {"id": "al_farah", "name": "Farah Sheikh", "grad_year": 2022, "current_role": "Full-Stack Engineer",
     "college": "col_auce", "company": "co_tcs",
     "skills": ["Python", "React", "REST APIs", "System Design"],
     "can_refer": ["role_tcs_digital"]},
    {"id": "al_ravi", "name": "Ravi Teja", "grad_year": 2021, "current_role": "Associate Consultant",
     "college": "col_gmr", "company": "co_accenture",
     "skills": ["Java", "SQL", "Git", "Communication"],
     "can_refer": ["role_accenture_ase"]},
    {"id": "al_ananya", "name": "Ananya Das", "grad_year": 2023, "current_role": "Systems Engineer",
     "college": "col_vnr", "company": "co_infosys",
     "skills": ["Java", "SQL", "Data Structures & Algorithms"],
     "can_refer": ["role_infosys_se"]},
    {"id": "al_deepak", "name": "Deepak Mishra", "grad_year": 2020, "current_role": "Project Engineer II",
     "college": "col_jntuk", "company": "co_wipro",
     "skills": ["Python", "SQL", "Communication"],
     "can_refer": ["role_wipro_pe"]},
    {"id": "al_isha", "name": "Isha Kapoor", "grad_year": 2019, "current_role": "SDE-2",
     "college": "col_vnr", "company": "co_amazon",
     "skills": ["Data Structures & Algorithms", "Java", "System Design", "AWS"],
     "can_refer": ["role_amazon_sde_intern"]},
    {"id": "al_nikhil", "name": "Nikhil Bansal", "grad_year": 2021, "current_role": "SWE II",
     "college": "col_auce", "company": "co_microsoft",
     "skills": ["Data Structures & Algorithms", "TypeScript", "React", "System Design"],
     "can_refer": ["role_ms_swe_intern"]},
    {"id": "al_pooja", "name": "Pooja Nair", "grad_year": 2022, "current_role": "Technology Analyst",
     "college": "col_gmr", "company": "co_deloitte",
     "skills": ["SQL", "Python", "Communication"],
     "can_refer": ["role_deloitte_analyst"]},
    {"id": "al_rohit", "name": "Rohit Sharma", "grad_year": 2020, "current_role": "Senior Analyst",
     "college": "col_gmr", "company": "co_deloitte",
     "skills": ["SQL", "Communication", "Git"],
     "can_refer": ["role_deloitte_analyst"]},
    {"id": "al_tanvi", "name": "Tanvi Joshi", "grad_year": 2023, "current_role": "Associate Software Engineer",
     "college": "col_jntuk", "company": "co_accenture",
     "skills": ["Java", "SQL", "Communication"],
     "can_refer": ["role_accenture_ase"]},
]

# Professional network edges between alumni (undirected in spirit, stored
# one-directional; the referral-path query traverses KNOWS in both
# directions with `-[:KNOWS*0..5]-`).
KNOWS_EDGES = [
    ("al_venkat", "al_meena", "worked on same team"),
    ("al_venkat", "al_ravi", "college seniors-juniors"),
    ("al_meena", "al_suresh", "met at a tech meetup"),
    ("al_ravi", "al_tanvi", "same onboarding batch"),
    ("al_suresh", "al_farah", "worked on same project"),
    ("al_farah", "al_nikhil", "former colleagues"),
    ("al_ananya", "al_isha", "college batchmates"),
    ("al_isha", "al_nikhil", "cross-company hackathon"),
    ("al_deepak", "al_rohit", "same college network"),
    ("al_rohit", "al_pooja", "team collaboration"),
    ("al_pooja", "al_venkat", "college seniors-juniors"),
    ("al_tanvi", "al_ananya", "referral program buddies"),
]

INTERVIEW_EXPERIENCES = [
    {"id": "ie_1", "alumni": "al_venkat", "role": "role_genc", "difficulty": "Medium",
     "date": "2024-08-10",
     "notes": "Pronunciation + fluency round first, then a coding round on basic SQL joins."},
    {"id": "ie_2", "alumni": "al_meena", "role": "role_genc_elevate", "difficulty": "Hard",
     "date": "2024-09-02",
     "notes": "Focused heavily on DSA and one system design question on caching."},
    {"id": "ie_3", "alumni": "al_isha", "role": "role_amazon_sde_intern", "difficulty": "Hard",
     "date": "2024-11-15",
     "notes": "Two DSA rounds and a bar-raiser round on leadership principles."},
    {"id": "ie_4", "alumni": "al_farah", "role": "role_tcs_digital", "difficulty": "Medium",
     "date": "2024-07-21",
     "notes": "Asked to build a small REST API live and explain the schema choices."},
]


class Command(BaseCommand):
    help = "Seed CognoDB with the campus placement / alumni referral network sample data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset", action="store_true",
            help="Delete all existing nodes/relationships before seeding.",
        )

    def handle(self, *args, **options):
        with get_session() as session:
            if options["reset"]:
                self.stdout.write("Wiping existing graph...")
                session.run("MATCH (n) DETACH DELETE n")

            self.stdout.write("Seeding colleges...")
            session.run(
                "UNWIND $rows AS row MERGE (c:College {id: row.id}) SET c.name = row.name",
                rows=COLLEGES,
            )

            self.stdout.write("Seeding skills...")
            session.run(
                "UNWIND $rows AS name MERGE (:Skill {id: 'sk_' + toLower(replace(replace(name,' ','_'),'&','and')), name: name})",
                rows=SKILLS,
            )

            self.stdout.write("Seeding companies...")
            session.run(
                "UNWIND $rows AS row MERGE (c:Company {id: row.id}) "
                "SET c.name = row.name, c.industry = row.industry",
                rows=COMPANIES,
            )

            self.stdout.write("Seeding roles + REQUIRES_SKILL...")
            for role in ROLES:
                session.run(
                    """
                    MATCH (c:Company {id: $company})
                    MERGE (r:Role {id: $id})
                    SET r.title = $title, r.level = $level
                    MERGE (c)-[:OFFERS_ROLE]->(r)
                    WITH r
                    UNWIND $skills AS skillName
                    MATCH (sk:Skill {name: skillName})
                    MERGE (r)-[:REQUIRES_SKILL]->(sk)
                    """,
                    **role,
                )

            self.stdout.write("Seeding students...")
            for st in STUDENTS:
                session.run(
                    """
                    MATCH (col:College {id: $college})
                    MERGE (s:Student {id: $id})
                    SET s.name = $name, s.branch = $branch, s.year = $year, s.cgpa = $cgpa
                    MERGE (s)-[:STUDIED_AT]->(col)
                    WITH s
                    UNWIND $skills AS skillName
                    MATCH (sk:Skill {name: skillName})
                    MERGE (s)-[:HAS_SKILL {level: 'proficient'}]->(sk)
                    """,
                    **st,
                )

            self.stdout.write("Seeding alumni...")
            for al in ALUMNI:
                session.run(
                    """
                    MATCH (col:College {id: $college})
                    MATCH (co:Company {id: $company})
                    MERGE (a:Alumni {id: $id})
                    SET a.name = $name, a.grad_year = $grad_year, a.current_role = $current_role
                    MERGE (a)-[:STUDIED_AT]->(col)
                    MERGE (a)-[:WORKS_AT {since: $grad_year}]->(co)
                    WITH a
                    UNWIND $skills AS skillName
                    MATCH (sk:Skill {name: skillName})
                    MERGE (a)-[:HAS_SKILL {level: 'expert'}]->(sk)
                    """,
                    **al,
                )
                for role_id in al["can_refer"]:
                    session.run(
                        "MATCH (a:Alumni {id: $aid}), (r:Role {id: $rid}) "
                        "MERGE (a)-[:CAN_REFER]->(r)",
                        aid=al["id"], rid=role_id,
                    )

            self.stdout.write("Seeding professional network (KNOWS)...")
            for a, b, context in KNOWS_EDGES:
                session.run(
                    "MATCH (a1:Alumni {id: $a}), (a2:Alumni {id: $b}) "
                    "MERGE (a1)-[:KNOWS {context: $context}]->(a2)",
                    a=a, b=b, context=context,
                )

            self.stdout.write("Seeding interview experiences...")
            for ie in INTERVIEW_EXPERIENCES:
                session.run(
                    """
                    MATCH (a:Alumni {id: $alumni}), (r:Role {id: $role})
                    MERGE (ie:InterviewExperience {id: $id})
                    SET ie.difficulty = $difficulty, ie.notes = $notes, ie.date = $date
                    MERGE (a)-[:SHARED]->(ie)
                    MERGE (ie)-[:ABOUT]->(r)
                    """,
                    **ie,
                )

        self.stdout.write(self.style.SUCCESS(
            f"Done. Seeded {len(COLLEGES)} colleges, {len(SKILLS)} skills, "
            f"{len(COMPANIES)} companies, {len(ROLES)} roles, {len(STUDENTS)} students, "
            f"{len(ALUMNI)} alumni, {len(KNOWS_EDGES)} KNOWS edges."
        ))
