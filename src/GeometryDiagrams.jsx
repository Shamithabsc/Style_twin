export function FaceShapeSvg({ shape, active = false }) {
  const stroke = active ? "#9b5561" : "#8b7c76";
  const fill = active ? "#f4e3e0" : "#f6f0ea";

  const paths = {
    Oval: "M50 12 C72 12 80 34 80 56 C80 80 68 96 50 96 C32 96 20 80 20 56 C20 34 28 12 50 12 Z",
    Round: "M50 18 C73 18 85 35 85 56 C85 77 73 92 50 92 C27 92 15 77 15 56 C15 35 27 18 50 18 Z",
    Square: "M24 22 L76 22 Q82 22 82 32 L82 70 Q82 88 64 90 L36 90 Q18 88 18 70 L18 32 Q18 22 24 22 Z",
    Heart: "M50 22 C66 10 86 24 83 46 C80 68 62 84 50 96 C38 84 20 68 17 46 C14 24 34 10 50 22 Z",
    Diamond: "M50 10 L70 30 L85 54 L67 80 L50 96 L33 80 L15 54 L30 30 Z",
    Oblong: "M50 8 C70 8 76 26 76 54 C76 82 70 98 50 98 C30 98 24 82 24 54 C24 26 30 8 50 8 Z",
  };

  return (
    <svg viewBox="0 0 100 108" width="66" height="72" role="img" aria-label={`${shape} face shape template`}>
      <path d={paths[shape] || paths.Oval} fill={fill} stroke={stroke} strokeWidth={active ? "2.4" : "1.5"} />
      <line x1="50" y1="12" x2="50" y2="94" stroke={stroke} strokeOpacity="0.25" strokeDasharray="3 3" strokeWidth="1" />
      <line x1="20" y1="54" x2="80" y2="54" stroke={stroke} strokeOpacity="0.25" strokeDasharray="3 3" strokeWidth="1" />
    </svg>
  );
}

export function CanthalTiltDiagramSvg() {
  const cases = [
    { label: "Positive (+)", desc: "Outer corner higher", y1: 30, y2: 18 },
    { label: "Neutral (±2°)", desc: "Level corner line", y1: 24, y2: 24 },
    { label: "Negative (−)", desc: "Outer corner lower", y1: 18, y2: 30 },
  ];

  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 10, margin: "14px 0 18px" }}>
      {cases.map((c) => (
        <div
          key={c.label}
          style={{
            padding: "12px 10px",
            borderRadius: 12,
            border: "1px solid #e4d8cd",
            background: "#fffdf9",
            textAlign: "center",
          }}
        >
          <svg viewBox="0 0 100 48" width="100%" height="44" aria-hidden="true">
            <line x1="12" y1="24" x2="88" y2="24" stroke="#d9cdc2" strokeDasharray="3 3" strokeWidth="1.2" />
            <path
              d={`M20 ${c.y1} Q50 ${Math.min(c.y1, c.y2) - 10} 80 ${c.y2} Q50 ${Math.max(c.y1, c.y2) + 9} 20 ${c.y1} Z`}
              fill="#f4e6e4"
              stroke="#6b5653"
              strokeWidth="1.3"
            />
            <circle cx="50" cy={(c.y1 + c.y2) / 2} r="7" fill="#5e4b45" />
            <line x1="20" y1={c.y1} x2="80" y2={c.y2} stroke="#9b5561" strokeWidth="2" />
            <circle cx="20" cy={c.y1} r="3" fill="#9b5561" />
            <circle cx="80" cy={c.y2} r="3" fill="#9b5561" />
          </svg>
          <strong style={{ display: "block", fontSize: 12, marginTop: 4 }}>{c.label}</strong>
          <small style={{ fontSize: 10.5, color: "#766862" }}>{c.desc}</small>
        </div>
      ))}
    </div>
  );
}

export function ProportionsDiagramSvg() {
  return (
    <div
      style={{
        padding: 16,
        borderRadius: 14,
        border: "1px solid #e4d8cd",
        background: "#fffdf9",
        textAlign: "center",
        marginBottom: 16,
      }}
    >
      <svg viewBox="0 0 260 190" width="100%" style={{ maxWidth: 260 }} role="img" aria-label="Facial proportion segments diagram">
        <ellipse cx="112" cy="94" rx="58" ry="78" fill="#f6efe8" stroke="#8f7f78" strokeWidth="1.5" />
        {/* Eyes */}
        <ellipse cx="86" cy="72" rx="14" ry="5.5" fill="#fff" stroke="#6d5d58" strokeWidth="1.2" />
        <ellipse cx="138" cy="72" rx="14" ry="5.5" fill="#fff" stroke="#6d5d58" strokeWidth="1.2" />
        <circle cx="86" cy="72" r="3.5" fill="#5a4943" />
        <circle cx="138" cy="72" r="3.5" fill="#5a4943" />
        {/* Nose */}
        <path d="M112 76 L104 108 L120 108" fill="none" stroke="#6d5d58" strokeWidth="1.2" />
        {/* Mouth */}
        <path d="M90 132 Q112 138 134 132" fill="none" stroke="#9b5561" strokeWidth="2" />

        {/* Horizontal spans */}
        <line x1="72" y1="56" x2="152" y2="56" stroke="#9b5561" strokeWidth="1.6" />
        <text x="112" y="51" textAnchor="middle" fontSize="8" fill="#783c47" fontWeight="700">eye span</text>

        <line x1="99" y1="115" x2="125" y2="115" stroke="#9b5561" strokeWidth="1.4" />
        <line x1="88" y1="145" x2="136" y2="145" stroke="#9b5561" strokeWidth="1.4" />
        <text x="112" y="155" textAnchor="middle" fontSize="8" fill="#783c47" fontWeight="700">mouth width</text>

        {/* Vertical segments a, b, c */}
        <line x1="184" y1="72" x2="184" y2="172" stroke="#7c6862" strokeWidth="1.4" />
        <line x1="178" y1="72" x2="190" y2="72" stroke="#7c6862" strokeWidth="1.4" />
        <line x1="178" y1="108" x2="190" y2="108" stroke="#7c6862" strokeWidth="1.4" />
        <line x1="178" y1="133" x2="190" y2="133" stroke="#7c6862" strokeWidth="1.4" />
        <line x1="178" y1="172" x2="190" y2="172" stroke="#7c6862" strokeWidth="1.4" />

        <text x="196" y="93" fontSize="9.5" fill="#783c47" fontWeight="700">a · eyes–nose</text>
        <text x="196" y="123" fontSize="9.5" fill="#783c47" fontWeight="700">b · nose–mouth</text>
        <text x="196" y="156" fontSize="9.5" fill="#783c47" fontWeight="700">c · mouth–chin</text>
      </svg>
    </div>
  );
}
