import { useEffect, useState } from "react";
import { api } from "../api.js";
import PathView from "../components/PathView.jsx";
import { EmptyState, ErrorState, Loading } from "../components/StatusStates.jsx";
import "./pages.css";

export default function ReferralFinder() {
  const [students, setStudents] = useState([]);
  const [companies, setCompanies] = useState([]);
  const [studentId, setStudentId] = useState("");
  const [companyId, setCompanyId] = useState("");
  const [roleId, setRoleId] = useState("");

  const [result, setResult] = useState({ status: "idle" });
  const [gap, setGap] = useState(null);

  useEffect(() => {
    Promise.all([api.students(""), api.companies()])
      .then(([s, c]) => {
        setStudents(s.students);
        setCompanies(c.companies);
        if (s.students.length) setStudentId(s.students[0].id);
        if (c.companies.length) setCompanyId(c.companies[0].id);
      })
      .catch(() => {});
  }, []);

  const activeCompany = companies.find((c) => c.id === companyId);
  const roles = activeCompany?.roles?.filter((r) => r.id) || [];

  useEffect(() => {
    setRoleId(roles[0]?.id || "");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [companyId]);

  async function runSearch() {
    if (!studentId || !companyId) return;
    setResult({ status: "loading" });
    setGap(null);
    try {
      const [candidates, path] = await Promise.all([
        api.referralCandidates(studentId, companyId),
        api.referralPath(studentId, companyId),
      ]);
      setResult({ status: "ready", candidates: candidates.candidates, path: path.path });
    } catch (err) {
      setResult({ status: "error", message: err.message });
    }
  }

  async function runSkillGap() {
    if (!studentId || !roleId) return;
    try {
      const data = await api.skillGap(studentId, roleId);
      setGap(data);
    } catch {
      setGap(null);
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Referral finder</h1>
        <p className="page-sub">
          Pick a student and a target company. This runs two graph queries: a 3-hop
          traversal ranking alumni by shared skills, and a variable-length shortest path
          across the alumni professional network — the kind of "who can reach whom"
          question a relational join struggles with.
        </p>
      </div>

      <div className="toolbar">
        <select className="select" value={studentId} onChange={(e) => setStudentId(e.target.value)}>
          {students.map((s) => (
            <option key={s.id} value={s.id}>
              {s.name}
            </option>
          ))}
        </select>
        <select className="select" value={companyId} onChange={(e) => setCompanyId(e.target.value)}>
          {companies.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
        <button className="btn" onClick={runSearch} disabled={!studentId || !companyId}>
          Find referral path
        </button>
      </div>

      {result.status === "idle" && (
        <EmptyState
          title="Choose a student and company"
          hint="Then run the search to see referral candidates and the shortest network path."
        />
      )}
      {result.status === "loading" && <Loading label="Traversing the graph" />}
      {result.status === "error" && <ErrorState message={result.message} />}

      {result.status === "ready" && (
        <>
          <h2 className="section-title">Shortest network path</h2>
          {result.path ? (
            <PathView path={result.path} />
          ) : (
            <EmptyState
              title="No path found within 5 hops"
              hint="This student's college network doesn't reach an alumnus at this company yet."
            />
          )}

          <h2 className="section-title">Referral candidates (ranked by shared skills)</h2>
          {result.candidates.length === 0 ? (
            <EmptyState
              title="No skill-matched alumni"
              hint="No alumni at this company share a skill with this student."
            />
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Alumnus</th>
                    <th>Current role</th>
                    <th>Shared skills</th>
                    <th>Open roles</th>
                    <th>Same college</th>
                  </tr>
                </thead>
                <tbody>
                  {result.candidates.map((c) => (
                    <tr key={c.alumni_id}>
                      <td>{c.alumni_name}</td>
                      <td>{c.current_role}</td>
                      <td>
                        <div className="tag-row">
                          {c.shared_skills.map((s) => (
                            <span className="tag tag-accent" key={s}>
                              {s}
                            </span>
                          ))}
                        </div>
                      </td>
                      <td>
                        <div className="tag-row">
                          {c.open_roles.filter(Boolean).map((r) => (
                            <span className="tag tag-amber" key={r}>
                              {r}
                            </span>
                          ))}
                        </div>
                      </td>
                      <td>{c.same_college ? "Yes" : "No"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {roles.length > 0 && (
            <>
              <h2 className="section-title">Skill gap for a specific role</h2>
              <div className="toolbar">
                <select className="select" value={roleId} onChange={(e) => setRoleId(e.target.value)}>
                  {roles.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.title}
                    </option>
                  ))}
                </select>
                <button className="btn btn-secondary" onClick={runSkillGap}>
                  Check gap
                </button>
              </div>
              {gap && (
                <div className="card">
                  <div style={{ marginBottom: 10 }}>
                    <strong>{gap.role}</strong>
                  </div>
                  <div className="tag-row" style={{ marginBottom: 10 }}>
                    {gap.matched_skills.filter(Boolean).map((s) => (
                      <span className="tag tag-accent" key={s}>
                        ✓ {s}
                      </span>
                    ))}
                  </div>
                  <div className="tag-row">
                    {gap.missing_skills.filter(Boolean).length === 0 ? (
                      <span className="tag tag-amber">No skill gaps — fully matched</span>
                    ) : (
                      gap.missing_skills
                        .filter(Boolean)
                        .map((s) => (
                          <span className="tag" style={{ borderColor: "#7a2f3f", color: "#f2617a" }} key={s}>
                            {s}
                          </span>
                        ))
                    )}
                  </div>
                </div>
              )}
            </>
          )}
        </>
      )}
    </div>
  );
}
