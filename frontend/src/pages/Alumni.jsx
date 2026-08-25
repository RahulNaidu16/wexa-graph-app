import { useEffect, useState } from "react";
import { api } from "../api.js";
import { EmptyState, ErrorState, Loading } from "../components/StatusStates.jsx";
import "./pages.css";

export default function Alumni() {
  const [q, setQ] = useState("");
  const [companyId, setCompanyId] = useState("");
  const [companies, setCompanies] = useState([]);
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    api.companies().then((d) => setCompanies(d.companies)).catch(() => {});
  }, []);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const data = await api.alumni(q, companyId);
        if (!cancelled) setState({ status: "ready", alumni: data.alumni });
      } catch (err) {
        if (!cancelled) setState({ status: "error", message: err.message });
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [q, companyId]);

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Alumni</h1>
        <p className="page-sub">
          Alumni nodes with the company they work at, shared skills, and the roles they've
          offered to refer for.
        </p>
      </div>

      <div className="toolbar">
        <input
          className="input"
          placeholder="Search by name…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <select className="select" value={companyId} onChange={(e) => setCompanyId(e.target.value)}>
          <option value="">All companies</option>
          {companies.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </div>

      {state.status === "loading" && <Loading label="Loading alumni" />}
      {state.status === "error" && <ErrorState message={state.message} />}
      {state.status === "ready" && state.alumni.length === 0 && (
        <EmptyState title="No alumni match" hint="Try clearing the filters." />
      )}
      {state.status === "ready" && state.alumni.length > 0 && (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Company</th>
                <th>Current role</th>
                <th>College</th>
                <th>Can refer for</th>
                <th>Skills</th>
              </tr>
            </thead>
            <tbody>
              {state.alumni.map((a) => (
                <tr key={a.id}>
                  <td>{a.name}</td>
                  <td>{a.company || "—"}</td>
                  <td>{a.current_role}</td>
                  <td>{a.college}</td>
                  <td>
                    <div className="tag-row">
                      {a.can_refer_for.filter(Boolean).map((r) => (
                        <span className="tag tag-amber" key={r}>
                          {r}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td>
                    <div className="tag-row">
                      {a.skills.filter(Boolean).map((sk) => (
                        <span className="tag" key={sk}>
                          {sk}
                        </span>
                      ))}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
