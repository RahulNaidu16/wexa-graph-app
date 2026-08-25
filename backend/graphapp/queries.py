"""
Every Cypher query the application runs, in one place, so they're easy to
read and defend independently of the view/HTTP layer. All queries are
parameterised -- values are always passed as query parameters (`$name`),
never string-formatted into the query text.

Graph model
-----------
Nodes:
  (:Student   {id, name, branch, year, cgpa})
  (:Alumni    {id, name, grad_year, current_role})
  (:College   {id, name})
  (:Company   {id, name, industry})
  (:Role      {id, title, level})
  (:Skill     {id, name})
  (:InterviewExperience {id, difficulty, notes, date})

Relationships:
  (Student)-[:STUDIED_AT]->(College)
  (Alumni)-[:STUDIED_AT]->(College)
  (Student)-[:HAS_SKILL {level}]->(Skill)
  (Alumni)-[:HAS_SKILL {level}]->(Skill)
  (Alumni)-[:WORKS_AT {since}]->(Company)
  (Company)-[:OFFERS_ROLE]->(Role)
  (Role)-[:REQUIRES_SKILL {importance}]->(Skill)
  (Alumni)-[:CAN_REFER]->(Role)
  (Alumni)-[:KNOWS {context}]->(Alumni)      -- professional network edge
  (Alumni)-[:SHARED]->(InterviewExperience)
  (InterviewExperience)-[:ABOUT]->(Role)
"""

# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

# Node counts per label, used for the dashboard stat cards.
STATS_BY_LABEL = """
MATCH (n)
WITH labels(n)[0] AS label, count(*) AS count
RETURN label, count
ORDER BY count DESC
"""

# A bounded sample of the graph (a few relationship types) so the dashboard
# can render a genuine, live snapshot of the data rather than a mock-up.
SAMPLE_SUBGRAPH = """
MATCH (a)-[r]->(b)
WHERE type(r) IN ['WORKS_AT', 'HAS_SKILL', 'CAN_REFER', 'KNOWS', 'STUDIED_AT']
RETURN a.id AS source_id, labels(a)[0] AS source_label, coalesce(a.name, a.title) AS source_name,
       type(r) AS rel_type,
       b.id AS target_id, labels(b)[0] AS target_label, coalesce(b.name, b.title) AS target_name
LIMIT $limit
"""

# ---------------------------------------------------------------------------
# Directories / search
# ---------------------------------------------------------------------------

LIST_STUDENTS = """
MATCH (s:Student)
WHERE $q = '' OR toLower(s.name) CONTAINS toLower($q)
OPTIONAL MATCH (s)-[:STUDIED_AT]->(col:College)
WITH s, col
OPTIONAL MATCH (s)-[:HAS_SKILL]->(sk:Skill)
RETURN s.id AS id, s.name AS name, s.branch AS branch, s.year AS year, s.cgpa AS cgpa,
       col.name AS college, collect(DISTINCT sk.name) AS skills
ORDER BY s.name
"""

LIST_ALUMNI = """
MATCH (a:Alumni)
WHERE ($q = '' OR toLower(a.name) CONTAINS toLower($q))
OPTIONAL MATCH (a)-[:WORKS_AT]->(c:Company)
WHERE $company_id = '' OR c.id = $company_id
WITH a, c
WHERE $company_id = '' OR c IS NOT NULL
OPTIONAL MATCH (a)-[:STUDIED_AT]->(col:College)
OPTIONAL MATCH (a)-[:HAS_SKILL]->(sk:Skill)
OPTIONAL MATCH (a)-[:CAN_REFER]->(r:Role)
RETURN a.id AS id, a.name AS name, a.grad_year AS grad_year, a.current_role AS current_role,
       c.name AS company, col.name AS college,
       collect(DISTINCT sk.name) AS skills, collect(DISTINCT r.title) AS can_refer_for
ORDER BY a.name
"""

LIST_COMPANIES_WITH_ROLES = """
MATCH (c:Company)
OPTIONAL MATCH (c)-[:OFFERS_ROLE]->(r:Role)
OPTIONAL MATCH (a:Alumni)-[:WORKS_AT]->(c)
RETURN c.id AS id, c.name AS name, c.industry AS industry,
       collect(DISTINCT {id: r.id, title: r.title, level: r.level}) AS roles,
       count(DISTINCT a) AS alumni_count
ORDER BY c.name
"""

# ---------------------------------------------------------------------------
# The two headline queries: multi-hop referral matching + variable-length
# shortest network path. Both are awkward or slow to express as SQL joins.
# ---------------------------------------------------------------------------

# Multi-hop (3 hops: Student -> Skill -> Alumni -> Company/Role) traversal
# that ranks referral candidates by shared skills and shared college.
REFERRAL_CANDIDATES = """
MATCH (s:Student {id: $student_id})-[:HAS_SKILL]->(sk:Skill)<-[:HAS_SKILL]-(a:Alumni)
      -[:WORKS_AT]->(c:Company {id: $company_id})
OPTIONAL MATCH (a)-[:CAN_REFER]->(r:Role)<-[:OFFERS_ROLE]-(c)
OPTIONAL MATCH (s)-[:STUDIED_AT]->(:College)<-[:STUDIED_AT]-(a)
WITH a, c, collect(DISTINCT sk.name) AS shared_skills, collect(DISTINCT r.title) AS open_roles,
     count(DISTINCT sk) AS shared_skill_count,
     size([(s)-[:STUDIED_AT]->(:College)<-[:STUDIED_AT]-(a) | 1]) > 0 AS same_college
RETURN a.id AS alumni_id, a.name AS alumni_name, a.current_role AS current_role,
       c.name AS company, shared_skills, shared_skill_count, open_roles, same_college
ORDER BY shared_skill_count DESC, same_college DESC
LIMIT 10
"""

# Variable-length shortest path over the professional KNOWS network,
# connecting a Student (via their college's alumni) to *any* alumnus
# already working at the target company. This kind of unbounded-depth
# "who can reach whom" traversal is exactly what a relational database
# struggles with -- it needs a recursive CTE that self-joins the same
# table an unknown number of times and still can't return an ordered path
# of typed nodes/relationships the way Cypher does natively.
SHORTEST_REFERRAL_PATH = """
MATCH (s:Student {id: $student_id})-[:STUDIED_AT]->(:College)<-[:STUDIED_AT]-(start:Alumni)
MATCH (end:Alumni)-[:WORKS_AT]->(c:Company {id: $company_id})
MATCH path = shortestPath((start)-[:KNOWS*0..5]-(end))
WITH path, c, length(path) AS hops
ORDER BY hops ASC
LIMIT 1
RETURN [n IN nodes(path) | {id: n.id, name: n.name, label: labels(n)[0]}] AS nodes,
       [r IN relationships(path) | type(r)] AS rel_types,
       hops, c.name AS company
"""

# ---------------------------------------------------------------------------
# Skill gap analysis for a specific student against a specific role.
# ---------------------------------------------------------------------------
SKILL_GAP = """
MATCH (r:Role {id: $role_id})-[:REQUIRES_SKILL]->(sk:Skill)
OPTIONAL MATCH (s:Student {id: $student_id})-[:HAS_SKILL]->(sk)
WITH r, sk, s
RETURN r.title AS role,
       collect(DISTINCT CASE WHEN s IS NULL THEN sk.name END) AS missing_skills,
       collect(DISTINCT CASE WHEN s IS NOT NULL THEN sk.name END) AS matched_skills
"""

# Interview experiences shared by alumni about a given role, useful context
# alongside a referral path.
INTERVIEW_EXPERIENCES_FOR_ROLE = """
MATCH (a:Alumni)-[:SHARED]->(ie:InterviewExperience)-[:ABOUT]->(r:Role {id: $role_id})
RETURN a.name AS alumni_name, ie.difficulty AS difficulty, ie.notes AS notes, ie.date AS date
ORDER BY ie.date DESC
"""
