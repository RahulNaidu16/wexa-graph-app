import { useEffect, useState } from "react";
import { api } from "../api.js";
import { EmptyState, ErrorState, Loading } from "../components/StatusStates.jsx";
import "./pages.css";

export default function Students() {
  const [q, setQ] = useState("");
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    let cancelled = false;
    setState((s) => (s.status === "ready" ? s : { status: "loading" }));
    (async () => {
      try {
        const data = await api.students(q);
        if (!cancelled) setState({ status: "ready", students: data.students });
      } catch (err) {
        if (!cancelled) setState({ status: "error", message: err.message });
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [q]);

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Students</h1>
        <p className="page-sub">
          Every student node, with the college they studied at and the skills they've
          logged.
        </p>
      </div>

      <div className="toolbar">
        <input
          className="input"
          placeholder="Search by name…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
      </div>

      {state.status === "loading" && <Loading label="Loading students" />}
      {state.status === "error" && <ErrorState message={state.message} />}
      {state.status === "ready" && state.students.length === 0 && (
        <EmptyState title="No students match" hint="Try a different search term." />
      )}
      {state.status === "ready" && state.students.length > 0 && (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>College</th>
                <th>Branch</th>
                <th>Year</th>
                <th>CGPA</th>
                <th>Skills</th>
              </tr>
            </thead>
            <tbody>
              {state.students.map((s) => (
                <tr key={s.id}>
                  <td>{s.name}</td>
                  <td>{s.college}</td>
                  <td>{s.branch}</td>
                  <td>{s.year}</td>
                  <td>{s.cgpa}</td>
                  <td>
                    <div className="tag-row">
                      {s.skills.map((sk) => (
                        <span className="tag tag-accent" key={sk}>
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
