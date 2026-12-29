import { useState } from "react";

export default function CalcAccordion({ calculation, confidence = "", defaultOpen = false }) {
  const [open, setOpen] = useState(defaultOpen);

  if (!calculation) return null;

  return (
    <div className="vs-calc-box">
      <button
        type="button"
        className="vs-calc-toggle"
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
      >
        <span>{open ? "▾" : "▸"}</span>
        How is this calculated?
      </button>

      {open && (
        <div className="vs-calc-body">
          <p>
            <strong>Metric:</strong> {calculation.metric}
          </p>
          {calculation.inputs && (
            <p>
              <strong>Inputs:</strong> {calculation.inputs}
            </p>
          )}
          {calculation.formula && (
            <p>
              <strong>Formula:</strong> <code>{calculation.formula}</code>
            </p>
          )}
          {calculation.steps?.length > 0 && (
            <>
              <strong style={{ display: "block", marginTop: 6 }}>Step-by-step:</strong>
              <ol>
                {calculation.steps.map((step, idx) => (
                  <li key={idx}>{step}</li>
                ))}
              </ol>
            </>
          )}
          {calculation.reference && (
            <p>
              <strong>Reference:</strong> {calculation.reference}
            </p>
          )}
          {confidence && (
            <p>
              <strong>Confidence:</strong> {confidence}
            </p>
          )}
          {calculation.limitations && (
            <p style={{ color: "#785745" }}>
              <strong>Limitations:</strong> {calculation.limitations}
            </p>
          )}
        </div>
      )}
    </div>
  );
}
