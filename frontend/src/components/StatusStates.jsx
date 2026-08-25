import "./StatusStates.css";

export function Loading({ label = "Loading" }) {
  return (
    <div className="state state-loading">
      <span className="state-spinner" aria-hidden="true" />
      <span>{label}…</span>
    </div>
  );
}

export function EmptyState({ title, hint }) {
  return (
    <div className="state state-empty">
      <div className="state-title">{title}</div>
      {hint && <div className="state-hint">{hint}</div>}
    </div>
  );
}

export function ErrorState({ message }) {
  const isUnreachable = /unreachable|CognoDB|backend API/i.test(message || "");
  return (
    <div className="state state-error">
      <div className="state-title">
        {isUnreachable ? "Can't reach the graph database" : "Something went wrong"}
      </div>
      <div className="state-hint">{message}</div>
      {isUnreachable && (
        <div className="state-hint">
          Check that <code className="mono">backend/.env</code> has your CognoDB
          URI and password, and that the Django server is running.
        </div>
      )}
    </div>
  );
}
