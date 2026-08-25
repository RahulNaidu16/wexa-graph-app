import { useMemo } from "react";
import "./GraphCanvas.css";

const COLUMN_ORDER = ["College", "Student", "Skill", "Alumni", "Company", "Role"];
const COLUMN_COLOR = {
  College: "#8b96ae",
  Student: "#45d8c4",
  Skill: "#5c6885",
  Alumni: "#f2a65a",
  Company: "#e9edf6",
  Role: "#f2617a",
};

const REL_COLOR = {
  STUDIED_AT: "#5c6885",
  HAS_SKILL: "#2a7a70",
  WORKS_AT: "#c9822f",
  CAN_REFER: "#f2a65a",
  KNOWS: "#f2617a",
};

/**
 * Renders a live sample of the graph as a columned diagram: one column per
 * node label (College, Student, Skill, Alumni, Company, Role), with edges
 * drawn as curves between columns. This is a deterministic layout (not a
 * physics simulation) so it stays legible and reproducible.
 */
export default function GraphCanvas({ edges = [], height = 420, onNodeClick }) {
  const { nodes, positioned, width } = useMemo(() => {
    const nodeMap = new Map();
    const add = (id, label, name) => {
      if (!id) return;
      if (!nodeMap.has(id)) nodeMap.set(id, { id, label, name: name || id });
    };
    edges.forEach((e) => {
      add(e.source_id, e.source_label, e.source_name);
      add(e.target_id, e.target_label, e.target_name);
    });

    const byColumn = {};
    COLUMN_ORDER.forEach((c) => (byColumn[c] = []));
    nodeMap.forEach((n) => {
      if (!byColumn[n.label]) byColumn[n.label] = [];
      byColumn[n.label].push(n);
    });

    const activeColumns = COLUMN_ORDER.filter((c) => byColumn[c]?.length);
    const colWidth = 168;
    const width = Math.max(activeColumns.length * colWidth, 500);
    const positioned = new Map();

    activeColumns.forEach((col, ci) => {
      const items = byColumn[col];
      const x = 70 + ci * colWidth;
      const gap = Math.min(48, (height - 60) / Math.max(items.length, 1));
      items.forEach((n, i) => {
        const y = 40 + i * gap + gap / 2;
        positioned.set(n.id, { ...n, x, y });
      });
    });

    return { nodes: nodeMap, positioned, width };
  }, [edges, height]);

  if (!edges.length) return null;

  return (
    <div className="graph-canvas scrollbar-thin">
      <svg width={width} height={height} role="img" aria-label="Sample graph visualization">
        <g>
          {edges.map((e, i) => {
            const a = positioned.get(e.source_id);
            const b = positioned.get(e.target_id);
            if (!a || !b) return null;
            const midX = (a.x + b.x) / 2;
            const path = `M ${a.x} ${a.y} C ${midX} ${a.y}, ${midX} ${b.y}, ${b.x} ${b.y}`;
            return (
              <path
                key={i}
                d={path}
                stroke={REL_COLOR[e.rel_type] || "#2a3a5a"}
                strokeWidth="1.2"
                fill="none"
                opacity="0.55"
              />
            );
          })}
        </g>
        <g>
          {[...positioned.values()].map((n) => (
            <g
              key={n.id}
              transform={`translate(${n.x}, ${n.y})`}
              className="graph-node"
              onClick={() => onNodeClick?.(n)}
            >
              <circle r="5.5" fill={COLUMN_COLOR[n.label] || "#8b96ae"} />
              <text x="10" y="4" className="graph-node-label">
                {n.name}
              </text>
            </g>
          ))}
        </g>
      </svg>
      <div className="graph-legend">
        {COLUMN_ORDER.filter((c) => COLUMN_COLOR[c]).map((c) => (
          <span key={c} className="graph-legend-item">
            <span className="graph-legend-dot" style={{ background: COLUMN_COLOR[c] }} />
            {c}
          </span>
        ))}
      </div>
    </div>
  );
}
