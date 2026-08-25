import { useEffect, useState } from "react";
import { api } from "../api.js";
import { EmptyState, ErrorState, Loading } from "../components/StatusStates.jsx";
import "./pages.css";

export default function Companies() {
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const data = await api.companies();
        if (!cancelled) setState({ status: "ready", companies: data.companies });
      } catch (err) {
        if (!cancelled) setState({ status: "error", message: err.message });
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Companies</h1>
        <p className="page-sub">
          Every company node, the roles it offers, and how many alumni currently work
          there.
        </p>
      </div>

      {state.status === "loading" && <Loading label="Loading companies" />}
      {state.status === "error" && <ErrorState message={state.message} />}
      {state.status === "ready" && state.companies.length === 0 && (
        <EmptyState title="No companies yet" hint="Seed the graph first." />
      )}
      {state.status === "ready" &&
        state.companies.map((c) => (
          <div className="company-card" key={c.id}>
            <div className="company-card-head">
              <div>
                <div className="company-name">{c.name}</div>
                <div className="company-industry">{c.industry}</div>
              </div>
              <span className="pill">{c.alumni_count} alumni here</span>
            </div>
            <div className="tag-row">
              {c.roles
                .filter((r) => r.id)
                .map((r) => (
                  <span className="tag tag-accent" key={r.id}>
                    {r.title} · {r.level}
                  </span>
                ))}
            </div>
          </div>
        ))}
    </div>
  );
}
