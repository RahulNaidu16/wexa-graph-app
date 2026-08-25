import "./PathView.css";

const LABEL_COLOR = {
  Student: "#45d8c4",
  Alumni: "#f2a65a",
  Company: "#e9edf6",
  College: "#8b96ae",
};

export default function PathView({ path }) {
  if (!path) return null;
  const { nodes, rel_types: relTypes, hops } = path;

  return (
    <div className="path-view">
      <div className="path-chain scrollbar-thin">
        {nodes.map((n, i) => (
          <div className="path-chain-item" key={n.id}>
            <div className="path-node" style={{ borderColor: LABEL_COLOR[n.label] || "#333" }}>
              <span className="path-node-label">{n.label}</span>
              <span className="path-node-name">{n.name}</span>
            </div>
            {i < relTypes.length && (
              <div className="path-edge">
                <span className="path-edge-line" />
                <span className="path-edge-type mono">{relTypes[i]}</span>
                <span className="path-edge-line" />
              </div>
            )}
          </div>
        ))}
      </div>
      <div className="path-meta">
        {hops} hop{hops === 1 ? "" : "s"} to reach an alumnus already at the target company.
      </div>
    </div>
  );
}
