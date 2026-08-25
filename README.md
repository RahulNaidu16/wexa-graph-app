# Pathway — Campus Placement &amp; Alumni Referral Graph

A small full-stack app that helps a student find the shortest way to a referral at a
target company, using CognoDB (a managed graph database, openCypher over Bolt) as the
data layer.

Built for the Wexa AI take-home assignment.

- **Backend**: Django + Django REST Framework, talking to CognoDB through the official
  `neo4j` Python driver.
- **Frontend**: React (Vite), no CSS framework — hand-rolled design system.
- **Database**: CognoDB Cloud (free `c0` instance).

---

## 1. The use case

Final-year students chasing placements usually have the same question: *"Does anyone I
know, or anyone my seniors know, work at company X — and can they refer me?"* Answering
that well means walking a chain of relationships: student → college → alumni → alumni's
professional network → company → open role. **Pathway** models exactly that chain as a
graph and lets a student search it interactively:

- **Referral candidates** — alumni at a target company who share skills with the
  student, ranked by overlap.
- **Shortest referral path** — the shortest chain of professional connections
  (`KNOWS` edges between alumni) that reaches someone already working at the target
  company, even when no *direct* alumni contact exists.
- **Skill gap** — what a specific role requires that the student doesn't have yet.

## 2. Why a graph database?

The two headline queries are the reason this problem is graph-shaped, not table-shaped:

1. **Unknown-depth path-finding.** "Is there a chain of people, of *any length up to 5*,
   connecting this student's network to someone at Company X?" is a variable-length
   traversal. In Cypher it's one line: `shortestPath((start)-[:KNOWS*0..5]-(end))`. In
   SQL, the same question needs a recursive CTE that self-joins a `knows` table an
   unknown number of times, has no native shortest-path semantics, and gets
   dramatically slower and harder to read as the network grows. CognoDB walks only the
   relationships that actually exist from a node, so this stays fast regardless of how
   large the overall graph gets — a relational join has no equivalent locality.

2. **Multi-hop ranking.** "Alumni who share a skill with this student AND work at this
   company AND can refer for a role there" is a 3–4 hop pattern
   (`Student → Skill → Alumni → Company → Role`). Expressing this in SQL means three or
   four `JOIN`s across skill-mapping tables, and the query reshapes every time the
   pattern gains a hop. In Cypher the pattern *is* the query — `MATCH` mirrors the
   shape of the question, and adding a hop means adding one more arrow.

Relationships here are first-class and the interesting questions are about *paths*
through them, not aggregates over rows — that's the textbook case for a graph database
over a relational one.

## 3. Data model

```
 (College) <--STUDIED_AT-- (Student) --HAS_SKILL--> (Skill) <--HAS_SKILL-- (Alumni)
     ^                                                                       |  |
     |                                                                       |  WORKS_AT
     +----------------------------STUDIED_AT----------------------------- (Alumni)
                                                                              |
                                                                       CAN_REFER
                                                                              |
                                                                              v
 (Company) --OFFERS_ROLE--> (Role) <--REQUIRES_SKILL-- (Skill)      (Alumni)--KNOWS-->(Alumni)

 (Alumni) --SHARED--> (InterviewExperience) --ABOUT--> (Role)
```

**Nodes**

| Label | Key properties |
|---|---|
| `Student` | `id`, `name`, `branch`, `year`, `cgpa` |
| `Alumni` | `id`, `name`, `grad_year`, `current_role` |
| `College` | `id`, `name` |
| `Company` | `id`, `name`, `industry` |
| `Role` | `id`, `title`, `level` |
| `Skill` | `id`, `name` |
| `InterviewExperience` | `id`, `difficulty`, `notes`, `date` |

**Relationships**

| Relationship | Direction | Meaning |
|---|---|---|
| `STUDIED_AT` | Student/Alumni → College | where they studied |
| `HAS_SKILL {level}` | Student/Alumni → Skill | skills held |
| `WORKS_AT {since}` | Alumni → Company | current employer |
| `OFFERS_ROLE` | Company → Role | roles a company hires for |
| `REQUIRES_SKILL {importance}` | Role → Skill | skills a role needs |
| `CAN_REFER` | Alumni → Role | alumnus is willing to refer for this role |
| `KNOWS {context}` | Alumni → Alumni | professional network edge |
| `SHARED` | Alumni → InterviewExperience | alumnus shared this experience |
| `ABOUT` | InterviewExperience → Role | which role the experience describes |

Full model + every seed row lives in
[`backend/graphapp/queries.py`](backend/graphapp/queries.py) (docstring) and
[`backend/graphapp/management/commands/seed_graph.py`](backend/graphapp/management/commands/seed_graph.py).

## 4. The main queries, explained

All queries live in [`backend/graphapp/queries.py`](backend/graphapp/queries.py) and are
always run parameterised through the driver (`session.run(query, **params)`) —
never string-concatenated.

- **`SHORTEST_REFERRAL_PATH`** — the variable-length traversal described above:
  finds the shortest `KNOWS` chain between an alumnus reachable from the student's
  college and an alumnus already at the target company.
- **`REFERRAL_CANDIDATES`** — the 3-hop `Student → Skill → Alumni → Company` pattern,
  ranked by shared-skill count and same-college boost.
- **`SKILL_GAP`** — compares a role's `REQUIRES_SKILL` set against the student's
  `HAS_SKILL` set.
- **`SAMPLE_SUBGRAPH`** — powers the live dashboard visualization.

## 5. Project structure

```
backend/
  placement_graph/        # Django project (settings, urls, wsgi)
  graphapp/
    db.py                 # Neo4j driver singleton + error handling
    queries.py             # every Cypher query, documented
    views.py               # thin REST views wrapping the queries
    urls.py
    management/commands/seed_graph.py   # loads sample data
  requirements.txt
  .env.example

frontend/
  src/
    api.js                 # fetch wrapper for the backend
    App.jsx                # layout + routes
    components/
      GraphCanvas.jsx       # live subgraph visualization (dashboard)
      PathView.jsx           # shortest-path chain visualization
      StatusStates.jsx       # loading / empty / error states
    pages/
      Dashboard.jsx
      Students.jsx
      Alumni.jsx
      Companies.jsx
      ReferralFinder.jsx     # the headline feature
  package.json
  .env.example
```

## 6. Setup

### 6.1 Create your CognoDB Cloud instance

1. Sign up at [console.cognodb.com/signup](https://console.cognodb.com/signup) (free
   tier, no card).
2. Create a free (`c0`) instance and pick a region.
3. Copy the connection URI (`bolt+s://<instance-id>.databases.cognodb.cloud`) and the
   generated password for user `cognodb` — **the password is shown once**.

### 6.2 Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: paste your NEO4J_URI and NEO4J_PASSWORD

python manage.py seed_graph          # loads sample data into CognoDB
python manage.py runserver           # http://localhost:8000
```

Re-run `python manage.py seed_graph --reset` any time to wipe and reload sample data.

### 6.3 Frontend

```bash
cd frontend
npm install
cp .env.example .env    # defaults to http://localhost:8000/api, edit if needed
npm run dev              # http://localhost:5173
```

### 6.4 Deploying

- **Backend**: any host that runs a Python web process (Render, Railway, Fly.io).
  Set `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `DJANGO_ALLOWED_HOSTS`, and
  `CORS_ALLOWED_ORIGINS` as environment variables — never commit `.env`. Run with
  `gunicorn placement_graph.wsgi:application`.
- **Frontend**: any static host (Vercel, Netlify, Cloudflare Pages). Set
  `VITE_API_BASE` to your deployed backend's `/api` URL at build time.
- Keep the CognoDB instance running until the reviewer has tried the live app.

## 7. Screenshots

_Add screenshots of the Dashboard, Referral Finder result, and Alumni directory here
before submitting._

## 8. AI assistance disclosure

Built with AI-assisted coding (Claude). Every design decision — the graph model, the
choice of which two queries to feature, the UI structure — was made by me and I can
walk through and defend any part of it.
