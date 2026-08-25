import { useEffect, useState } from "react";
import { api } from "../api.js";
import GraphCanvas from "../components/GraphCanvas.jsx";
import { EmptyState, ErrorState, Loading } from "../components/StatusStates.jsx";
import "./pages.css";

export default function Dashboard() {
  const [state, setState] = useState({ status: "loading" });

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [stats, sample] = await Promise.all([api.stats(), api.graphSample(60)]);
        if (!cancelled) setState({ status: "ready", stats, sample });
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
        <h1 className="page-title">Placement &amp; referral graph</h1>
        <p className="page-sub">
          A live view of the CognoDB graph backing this app: students, alumni, colleges,
          companies, roles and skills, and how they connect.
        </p>
      </div>

      {state.status === "loading" && <Loading label="Connecting to CognoDB" />}
      {state.status === "error" && <ErrorState message={state.message} />}

      {state.status === "ready" && (
        <>
          <div className="stat-grid">
            {state.stats.counts.map((c) => (
              <div className="stat-card" key={c.label}>
                <div className="stat-value">{c.count}</div>
                <div className="stat-label">{c.label}s</div>
              </div>
            ))}
          </div>

          <h2 className="section-title">Live sample subgraph</h2>
          {state.sample.edges.length ? (
            <GraphCanvas edges={state.sample.edges} height={460} />
          ) : (
            <EmptyState
              title="No data yet"
              hint="Run `python manage.py seed_graph` in the backend to load sample data."
            />
          )}
        </>
      )}
    </div>
  );
}
