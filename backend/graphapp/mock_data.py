"""
Mock data layer for testing without CognoDB credentials.
Returns realistic sample data matching the graph schema.
"""

# Mock Students
STUDENTS = [
    {
        "id": "s1",
        "name": "Rahul Kumar",
        "branch": "CSE",
        "year": 4,
        "cgpa": 8.5,
        "college": "IIT Delhi",
        "skills": ["Python", "Django", "React", "SQL"],
    },
    {
        "id": "s2",
        "name": "Priya Sharma",
        "branch": "IT",
        "year": 4,
        "cgpa": 8.9,
        "college": "BITS Pilani",
        "skills": ["Java", "Spring Boot", "Kubernetes", "AWS"],
    },
    {
        "id": "s3",
        "name": "Amit Patel",
        "branch": "CSE",
        "year": 3,
        "cgpa": 7.8,
        "college": "IIT Bombay",
        "skills": ["Python", "Machine Learning", "TensorFlow", "React"],
    },
]

# Mock Alumni
ALUMNI = [
    {
        "id": "a1",
        "name": "Vikas Singh",
        "grad_year": 2021,
        "current_role": "Senior Software Engineer",
        "company": "Google",
        "college": "IIT Delhi",
        "skills": ["Python", "Go", "Kubernetes", "Distributed Systems"],
        "can_refer_for": ["Backend Engineer", "DevOps Engineer"],
    },
    {
        "id": "a2",
        "name": "Deepa Iyer",
        "grad_year": 2020,
        "current_role": "Product Manager",
        "company": "Microsoft",
        "college": "BITS Pilani",
        "skills": ["Java", "Product Strategy", "Leadership"],
        "can_refer_for": ["PM Associate", "Business Analyst"],
    },
    {
        "id": "a3",
        "name": "Arjun Das",
        "grad_year": 2022,
        "current_role": "Data Scientist",
        "company": "Amazon",
        "college": "IIT Bombay",
        "skills": ["Python", "Machine Learning", "AWS", "SQL"],
        "can_refer_for": ["ML Engineer", "Data Scientist"],
    },
    {
        "id": "a4",
        "name": "Neha Gupta",
        "grad_year": 2021,
        "current_role": "Frontend Engineer",
        "company": "Google",
        "college": "BITS Pilani",
        "skills": ["React", "JavaScript", "TypeScript", "CSS"],
        "can_refer_for": ["Frontend Engineer", "Full Stack Engineer"],
    },
    {
        "id": "a5",
        "name": "Rohan Mehta",
        "grad_year": 2020,
        "current_role": "Backend Engineer",
        "company": "Amazon",
        "college": "IIT Delhi",
        "skills": ["Java", "Spring Boot", "Microservices", "AWS"],
        "can_refer_for": ["Backend Engineer", "DevOps Engineer"],
    },
]

# Mock Companies
COMPANIES = [
    {
        "id": "c1",
        "name": "Google",
        "industry": "Technology",
        "roles": [
            {"id": "r1", "title": "Senior Software Engineer", "level": "L4"},
            {"id": "r2", "title": "Backend Engineer", "level": "L3"},
        ],
        "alumni_count": 2,
    },
    {
        "id": "c2",
        "name": "Microsoft",
        "industry": "Technology",
        "roles": [
            {"id": "r3", "title": "PM Associate", "level": "L3"},
            {"id": "r4", "title": "Business Analyst", "level": "L2"},
        ],
        "alumni_count": 1,
    },
    {
        "id": "c3",
        "name": "Amazon",
        "industry": "Technology",
        "roles": [
            {"id": "r5", "title": "ML Engineer", "level": "L4"},
            {"id": "r6", "title": "Data Scientist", "level": "L3"},
        ],
        "alumni_count": 2,
    },
    {
        "id": "c4",
        "name": "Meta",
        "industry": "Technology",
        "roles": [
            {"id": "r7", "title": "Full Stack Engineer", "level": "L3"},
            {"id": "r8", "title": "Frontend Engineer", "level": "L3"},
        ],
        "alumni_count": 1,
    },
]

def get_stats():
    """Return node counts by label"""
    return [
        {"label": "Alumni", "count": len(ALUMNI)},
        {"label": "Student", "count": len(STUDENTS)},
        {"label": "Company", "count": len(COMPANIES)},
        {"label": "Role", "count": sum(len(c["roles"]) for c in COMPANIES)},
        {"label": "Skill", "count": 15},
        {"label": "College", "count": 3},
    ]

def get_sample_subgraph(limit=60):
    """Return a sample of graph edges"""
    edges = []
    
    # Alumni WORKS_AT Company
    for alumni in ALUMNI:
        edges.append({
            "source_id": alumni["id"],
            "source_label": "Alumni",
            "source_name": alumni["name"],
            "rel_type": "WORKS_AT",
            "target_id": alumni["company"].replace(" ", "_").lower(),
            "target_label": "Company",
            "target_name": alumni["company"],
        })
    
    # Student HAS_SKILL and Alumni HAS_SKILL
    for student in STUDENTS:
        for skill in student["skills"][:2]:
            edges.append({
                "source_id": student["id"],
                "source_label": "Student",
                "source_name": student["name"],
                "rel_type": "HAS_SKILL",
                "target_id": f"sk_{skill.lower()}",
                "target_label": "Skill",
                "target_name": skill,
            })
    
    return edges[:limit]

def list_students(q=""):
    """Search students by name"""
    results = []
    for student in STUDENTS:
        if not q or q.lower() in student["name"].lower():
            results.append({
                "id": student["id"],
                "name": student["name"],
                "branch": student["branch"],
                "year": student["year"],
                "cgpa": student["cgpa"],
                "college": student["college"],
                "skills": student["skills"],
            })
    return results

def list_alumni(q="", company_id=""):
    """Search alumni, optionally filtered by company"""
    results = []
    for alumni in ALUMNI:
        name_match = not q or q.lower() in alumni["name"].lower()
        company_match = not company_id or company_id in alumni["company"].lower()
        
        if name_match and company_match:
            results.append({
                "id": alumni["id"],
                "name": alumni["name"],
                "grad_year": alumni["grad_year"],
                "current_role": alumni["current_role"],
                "company": alumni["company"],
                "college": alumni["college"],
                "skills": alumni["skills"],
                "can_refer_for": alumni["can_refer_for"],
            })
    return results

def list_companies():
    """List all companies with their roles"""
    return [
        {
            "id": c["id"],
            "name": c["name"],
            "industry": c["industry"],
            "roles": c["roles"],
            "alumni_count": c["alumni_count"],
        }
        for c in COMPANIES
    ]

def get_referral_candidates(student_id, company_id):
    """Find alumni at target company who share skills with student"""
    student = next((s for s in STUDENTS if s["id"] == student_id), None)
    if not student:
        return []
    
    candidates = []
    for alumni in ALUMNI:
        if alumni["company"].lower() == company_id or company_id in alumni["company"].lower():
            shared_skills = [sk for sk in alumni["skills"] if sk in student["skills"]]
            if shared_skills:
                candidates.append({
                    "alumni_id": alumni["id"],
                    "alumni_name": alumni["name"],
                    "current_role": alumni["current_role"],
                    "company": alumni["company"],
                    "shared_skills": shared_skills,
                    "shared_skill_count": len(shared_skills),
                    "open_roles": alumni["can_refer_for"],
                    "same_college": alumni["college"] == student["college"],
                })
    
    # Sort by shared skills, then same college
    candidates.sort(
        key=lambda x: (-x["shared_skill_count"], -x["same_college"])
    )
    return candidates

def get_shortest_referral_path(student_id, company_id):
    """Find shortest path from student's college network to someone at target company"""
    # Simple mock: return a 2-3 hop path
    student = next((s for s in STUDENTS if s["id"] == student_id), None)
    alumni_at_company = [a for a in ALUMNI if company_id in a["company"].lower()]
    
    if not student or not alumni_at_company:
        return None
    
    target_alumni = alumni_at_company[0]
    
    # Create a simple 3-hop path
    return {
        "nodes": [
            {"id": student["id"], "name": student["name"], "label": "Student"},
            {"id": "a_college", "name": student["college"], "label": "College"},
            {
                "id": "a_intermediate",
                "name": "Priya Sharma",
                "label": "Alumni",
            },
            {"id": target_alumni["id"], "name": target_alumni["name"], "label": "Alumni"},
        ],
        "rel_types": ["STUDIED_AT", "STUDIED_AT", "KNOWS"],
        "hops": 3,
        "company": target_alumni["company"],
    }

def get_skill_gap(student_id, role_id):
    """Get skill gap for student against a role"""
    student = next((s for s in STUDENTS if s["id"] == student_id), None)
    if not student:
        return {"role": None, "missing_skills": [], "matched_skills": []}
    
    # Mock skill requirements for roles
    role_skills = {
        "r1": ["Go", "Distributed Systems", "Kubernetes"],
        "r2": ["Java", "Microservices", "AWS"],
        "r3": ["Product Strategy", "Leadership"],
    }
    
    role_skill_list = role_skills.get(role_id, [])
    matched = [sk for sk in role_skill_list if sk in student["skills"]]
    missing = [sk for sk in role_skill_list if sk not in student["skills"]]
    
    return {
        "role": f"Role {role_id}",
        "missing_skills": missing,
        "matched_skills": matched,
    }

def get_interview_experiences(role_id):
    """Get interview experiences for a role"""
    experiences = [
        {
            "alumni_name": "Vikas Singh",
            "difficulty": "medium",
            "notes": "Good discussion about system design. Ask about their distributed systems experience.",
            "date": "2024-06-15",
        },
        {
            "alumni_name": "Neha Gupta",
            "difficulty": "easy",
            "notes": "Focused on product knowledge and previous work experience.",
            "date": "2024-06-20",
        },
    ]
    return experiences
