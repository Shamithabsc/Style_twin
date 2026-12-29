import { useEffect, useRef, useState } from "react";
import CalcAccordion from "./CalcAccordion";
import ColorResultsView from "./ColorResultsView";
import { ExpandedCelebrityMatchesSection } from "./CelebrityMatchCards";
import {
  CanthalTiltDiagramSvg,
  FaceShapeSvg,
  ProportionsDiagramSvg,
} from "./GeometryDiagrams";
import OutfitRecommendations from "./OutfitRecommendationCard";
import hairImg from "./assets/look-hair-editorial.jpg";
import makeupImg from "./assets/look-makeup-editorial.jpg";
import outfitImg from "./assets/look-outfit-editorial.jpg";

const TABS = [
  { id: "overview", label: "Overview" },
  { id: "face_shape", label: "Face Shape" },
  { id: "symmetry", label: "Symmetry & Mirror" },
  { id: "eye_tilt", label: "Eye & Canthal Tilt" },
  { id: "proportions", label: "Facial Proportions" },
  { id: "color", label: "Personal Color" },
  { id: "celebrities", label: "Celebrity Matches" },
  { id: "styling", label: "Hair, Makeup & Outfits" },
];

function AnnotatedPhoto({ previewUrl, mode, geometry }) {
  if (!previewUrl) return null;

  const fs = geometry?.face_shape?.overlay;
  const sym = geometry?.symmetry?.overlay;
  const tilt = geometry?.canthal_tilt?.overlay;
  const prop = geometry?.proportions?.overlay;

  const toPct = (pt) => `${pt[0] * 100},${pt[1] * 100}`;

  return (
    <div className="vs-photo-panel">
      <div className="vs-annotated-wrap">
        <img src={previewUrl} alt="Uploaded portrait with geometry overlay" />
        <svg
          className="vs-annotated-svg"
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          {mode === "face_shape" && fs && (
            <>
              <line
                x1={fs.length_line[0][0] * 100}
                y1={fs.length_line[0][1] * 100}
                x2={fs.length_line[1][0] * 100}
                y2={fs.length_line[1][1] * 100}
                stroke="#ffffff"
                strokeWidth="0.55"
                strokeDasharray="1.5 1.2"
              />
              {[fs.forehead_line, fs.cheek_line, fs.jaw_line].map((ln, idx) => (
                <g key={idx}>
                  <line
                    x1={ln[0][0] * 100}
                    y1={ln[0][1] * 100}
                    x2={ln[1][0] * 100}
                    y2={ln[1][1] * 100}
                    stroke="#9b5561"
                    strokeWidth="0.7"
                  />
                  <circle cx={ln[0][0] * 100} cy={ln[0][1] * 100} r="1" fill="#fff" stroke="#9b5561" strokeWidth="0.4" />
                  <circle cx={ln[1][0] * 100} cy={ln[1][1] * 100} r="1" fill="#fff" stroke="#9b5561" strokeWidth="0.4" />
                </g>
              ))}
            </>
          )}

          {mode === "symmetry" && sym && (
            <>
              <line
                x1={sym.midline[0][0] * 100}
                y1={sym.midline[0][1] * 100}
                x2={sym.midline[1][0] * 100}
                y2={sym.midline[1][1] * 100}
                stroke="#ffffff"
                strokeWidth="0.6"
                strokeDasharray="1.5 1"
              />
              {sym.pairs.map((p, idx) => (
                <g key={idx}>
                  <line
                    x1={p.left[0] * 100}
                    y1={p.left[1] * 100}
                    x2={p.right[0] * 100}
                    y2={p.right[1] * 100}
                    stroke="#f4d8d4"
                    strokeOpacity="0.65"
                    strokeWidth="0.32"
                  />
                  <circle cx={p.left[0] * 100} cy={p.left[1] * 100} r="0.8" fill="#9b5561" stroke="#fff" strokeWidth="0.25" />
                  <circle cx={p.right[0] * 100} cy={p.right[1] * 100} r="0.8" fill="#9b5561" stroke="#fff" strokeWidth="0.25" />
                </g>
              ))}
            </>
          )}

          {mode === "eye_tilt" && tilt && (
            <>
              {[tilt.left_line, tilt.right_line].map((ln, idx) => (
                <g key={idx}>
                  <line
                    x1={ln[0][0] * 100}
                    y1={ln[0][1] * 100}
                    x2={ln[1][0] * 100}
                    y2={ln[1][1] * 100}
                    stroke="#ffffff"
                    strokeWidth="0.8"
                  />
                  <circle cx={ln[0][0] * 100} cy={ln[0][1] * 100} r="1.15" fill="#9b5561" stroke="#fff" strokeWidth="0.35" />
                  <circle cx={ln[1][0] * 100} cy={ln[1][1] * 100} r="1.15" fill="#9b5561" stroke="#fff" strokeWidth="0.35" />
                </g>
              ))}
            </>
          )}

          {mode === "proportions" && prop && (
            <>
              {[prop.eye_span_line, prop.nose_width_line, prop.mouth_width_line].map(
                (ln, idx) => (
                  <line
                    key={idx}
                    x1={ln[0][0] * 100}
                    y1={ln[0][1] * 100}
                    x2={ln[1][0] * 100}
                    y2={ln[1][1] * 100}
                    stroke="#ffffff"
                    strokeWidth="0.65"
                  />
                )
              )}
              {prop.vertical_ticks?.length > 1 && (
                <polyline
                  fill="none"
                  stroke="#9b5561"
                  strokeWidth="0.65"
                  points={prop.vertical_ticks.map(toPct).join(" ")}
                />
              )}
              {prop.vertical_ticks?.map((pt, idx) => (
                <circle
                  key={`vt-${idx}`}
                  cx={pt[0] * 100}
                  cy={pt[1] * 100}
                  r="1"
                  fill="#fff"
                  stroke="#9b5561"
                  strokeWidth="0.35"
                />
              ))}
            </>
          )}
        </svg>
      </div>
      <div className="vs-photo-caption">
        <span>478 landmarks · Roll-corrected ({geometry?.roll_correction_deg ?? 0}°)</span>
        <span>Pose: {geometry?.yaw_ratio > 0.14 ? "Slight turn" : "Front-facing"}</span>
      </div>
    </div>
  );
}

function MirrorComparison({ previewUrl, midlineXNorm = 0.5 }) {
  const leftCanvasRef = useRef(null);
  const rightCanvasRef = useRef(null);

  useEffect(() => {
    if (!previewUrl) return;
    const img = new Image();
    img.onload = () => {
      const midPx = Math.round(img.width * Math.min(Math.max(midlineXNorm, 0.25), 0.75));

      const drawMirror = (canvas, side) => {
        if (!canvas) return;
        const w = img.width;
        const h = img.height;
        canvas.width = w;
        canvas.height = h;
        const ctx = canvas.getContext("2d");
        ctx.clearRect(0, 0, w, h);

        if (side === "left") {
          // Draw left half normally up to midPx
          ctx.drawImage(img, 0, 0, midPx, h, 0, 0, midPx, h);
          // Mirror left half to right side
          ctx.save();
          ctx.translate(midPx * 2, 0);
          ctx.scale(-1, 1);
          ctx.drawImage(img, 0, 0, midPx, h, 0, 0, midPx, h);
          ctx.restore();
        } else {
          const rightW = w - midPx;
          // Draw right half normally
          ctx.drawImage(img, midPx, 0, rightW, h, midPx, 0, rightW, h);
          // Mirror right half onto left side
          ctx.save();
          ctx.translate(midPx * 2, 0);
          ctx.scale(-1, 1);
          ctx.drawImage(img, midPx, 0, rightW, h, midPx, 0, rightW, h);
          ctx.restore();
        }
      };

      drawMirror(leftCanvasRef.current, "left");
      drawMirror(rightCanvasRef.current, "right");
    };
    img.src = previewUrl;
  }, [previewUrl, midlineXNorm]);

  if (!previewUrl) return null;

  return (
    <div className="vs-mirror-grid">
      <figure className="vs-mirror-tile">
        <canvas ref={leftCanvasRef} aria-label="Left half mirrored comparison" />
        <figcaption>Left Half Mirrored</figcaption>
      </figure>
      <figure className="vs-mirror-tile">
        <img src={previewUrl} alt="Original front-facing portrait" />
        <figcaption>Original Portrait</figcaption>
      </figure>
      <figure className="vs-mirror-tile">
        <canvas ref={rightCanvasRef} aria-label="Right half mirrored comparison" />
        <figcaption>Right Half Mirrored</figcaption>
      </figure>
    </div>
  );
}

export default function StudioDashboard({
  studioData,
  photos,
  preferences,
  isColorSaved,
  onSaveColor,
  onRematchCelebrities,
  matchesLoading,
  matchesError,
  onNewUpload,
}) {
  const [activeTab, setActiveTab] = useState("overview");
  const [showExperimental, setShowExperimental] = useState(false);

  const quality = studioData?.quality || {};
  const geometry = studioData?.geometry || {};
  const fs = geometry?.face_shape || {};
  const sym = geometry?.symmetry || {};
  const tilt = geometry?.canthal_tilt || {};
  const prop = geometry?.proportions || {};
  const expBal = geometry?.experimental_balance || {};
  const colorAnalysis = studioData?.color_analysis || {};
  const bodyProfile = studioData?.body_profile || null;
  const recommendations = studioData?.recommendations || {};
  const celebMatches = studioData?.celebrity_matches || null;

  return (
    <div className="vs-container vs-dashboard">
      {/* Top Studio Tab Rail */}
      <div className="vs-tab-rail" role="tablist" aria-label="Studio analysis sections">
        {TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            role="tab"
            aria-selected={activeTab === t.id}
            className={`vs-tab ${activeTab === t.id ? "active" : ""}`}
            onClick={() => setActiveTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Quality Warning if photo has exposure/pose/blur issues */}
      {quality.suitable_for_color === false && (
        <div className="vs-error-banner" role="alert">
          <strong>Photo Quality Notice ({quality.confidence_level}):</strong>{" "}
          {(quality.warnings || []).join(" ")}{" "}
          {quality.tips?.length > 0 && `Tip: ${quality.tips[0]}`}{" "}
          <button type="button" className="vs-link-btn" onClick={onNewUpload}>
            Upload a clearer photo
          </button>
        </div>
      )}

      {/* 1. OVERVIEW TAB */}
      {activeTab === "overview" && (
        <div>
          <article className="vs-summary-hero">
            <div className="vs-summary-photo">
              <img src={photos.frontPreview} alt="Your analyzed studio portrait" />
            </div>
            <div className="vs-summary-body">
              <span className="vs-eyebrow">YOUR STYLE STUDIO SUMMARY</span>
              <h2>Your Appearance & Style Profile</h2>
              <p>{recommendations.summary || studioData.disclaimer}</p>

              <div className="vs-kpi-strip">
                <button
                  type="button"
                  className="vs-kpi"
                  onClick={() => setActiveTab("face_shape")}
                >
                  <span>Face Shape</span>
                  <strong>{fs.primary_shape || "—"}</strong>
                  <small>{fs.primary_share_pct}% match share →</small>
                </button>
                <button
                  type="button"
                  className="vs-kpi"
                  onClick={() => setActiveTab("color")}
                >
                  <span>Color Season</span>
                  <strong>{colorAnalysis?.top_season?.name || "—"}</strong>
                  <small>{colorAnalysis?.extracted_features?.undertone} undertone →</small>
                </button>
                <button
                  type="button"
                  className="vs-kpi"
                  onClick={() => setActiveTab("symmetry")}
                >
                  <span>Symmetry</span>
                  <strong>{sym.overall_score ?? "—"}/100</strong>
                  <small>6 regions measured →</small>
                </button>
                <button
                  type="button"
                  className="vs-kpi"
                  onClick={() => setActiveTab("eye_tilt")}
                >
                  <span>Canthal Tilt</span>
                  <strong>{tilt.average_deg != null ? `${tilt.average_deg > 0 ? "+" : ""}${tilt.average_deg}°` : "—"}</strong>
                  <small>{tilt.classification || "Eye angle"} →</small>
                </button>
              </div>

              <div style={{ display: "flex", flexWrap: "wrap", gap: 10 }}>
                <button
                  type="button"
                  className="vs-btn-primary"
                  onClick={() => setActiveTab("styling")}
                >
                  View Hair, Makeup & Outfits →
                </button>
                <button
                  type="button"
                  className="vs-btn-ghost"
                  onClick={onNewUpload}
                >
                  Upload new photos
                </button>
              </div>
            </div>
          </article>

          {/* Optional extra uploaded reference photos */}
          {(photos.sidePreview || photos.bodyPreview || bodyProfile) && (
            <div className="vs-region-grid">
              {photos.sidePreview && (
                <div className="vs-region-card">
                  <strong>Side Profile Reference</strong>
                  <div style={{ marginTop: 10, maxHeight: 220, overflow: "hidden", borderRadius: 10 }}>
                    <img
                      src={photos.sidePreview}
                      alt="Side profile visual reference"
                      style={{ width: "100%", height: 220, objectFit: "cover" }}
                    />
                  </div>
                  <small>Saved for visual comparison alongside front-facing geometry.</small>
                </div>
              )}
              {(photos.bodyPreview || bodyProfile) && (
                <div className="vs-region-card">
                  <strong>Body Profile{bodyProfile ? `: ${bodyProfile.body_shape}` : ""}</strong>
                  {photos.bodyPreview && (
                    <div style={{ marginTop: 10, maxHeight: 220, overflow: "hidden", borderRadius: 10 }}>
                      <img
                        src={photos.bodyPreview}
                        alt="Full body visual reference"
                        style={{ width: "100%", height: 220, objectFit: "cover" }}
                      />
                    </div>
                  )}
                  <small>
                    {bodyProfile?.message ||
                      "Add optional body measurements during setup to calculate circumference ratios."}
                  </small>
                </div>
              )}
            </div>
          )}

          <div className="vs-note-banner">{studioData.disclaimer}</div>
        </div>
      )}

      {/* 2. FACE SHAPE TAB */}
      {activeTab === "face_shape" && (
        <div className="vs-split">
          <AnnotatedPhoto previewUrl={photos.frontPreview} mode="face_shape" geometry={geometry} />
          <div>
            <span className="vs-eyebrow">NORMALIZED RATIO CLASSIFICATION</span>
            <h3 className="vs-sec-title">
              {fs.primary_shape} (Runner-up: {fs.runner_up_shape})
            </h3>
            <p className="vs-sec-sub">{fs.explanation}</p>

            <div className="vs-shape-grid">
              {(fs.similarity_distribution || []).map((item, idx) => (
                <div
                  key={item.shape}
                  className={`vs-shape-tile ${idx === 0 ? "active" : idx === 1 ? "runner" : ""}`}
                >
                  <FaceShapeSvg shape={item.shape} active={idx === 0} />
                  <strong>{item.shape}</strong>
                  <span>{item.similarity_share_pct}% share</span>
                </div>
              ))}
            </div>

            {(fs.similarity_distribution || []).map((item) => (
              <div className="vs-bar-row" key={`bar-${item.shape}`}>
                <span>{item.shape}</span>
                <div className="vs-bar-bg">
                  <div className="vs-bar-fg" style={{ width: `${item.similarity_share_pct}%` }} />
                </div>
                <strong>{item.similarity_share_pct}%</strong>
              </div>
            ))}

            <div className="vs-note-banner" style={{ marginTop: 16 }}>
              {fs.note}
            </div>

            <CalcAccordion calculation={fs.calculation} confidence={fs.confidence} defaultOpen />
          </div>
        </div>
      )}

      {/* 3. SYMMETRY & MIRROR TAB */}
      {activeTab === "symmetry" && (
        <div className="vs-split">
          <AnnotatedPhoto previewUrl={photos.frontPreview} mode="symmetry" geometry={geometry} />
          <div>
            <span className="vs-eyebrow">BILATERAL MIDLINE COMPARISON</span>
            <h3 className="vs-sec-title">Symmetry Index: {sym.overall_score}/100</h3>
            <p className="vs-sec-sub">{sym.explanation}</p>

            <MirrorComparison
              previewUrl={photos.frontPreview}
              midlineXNorm={sym.midline_x_norm}
            />

            <div className="vs-region-grid">
              {(sym.regions || []).map((r) => (
                <div className="vs-region-card" key={r.id}>
                  <div className="vs-region-top">
                    <strong>{r.label}</strong>
                    <span>{r.symmetry_score}/100</span>
                  </div>
                  <div className="vs-bar-bg">
                    <div className="vs-bar-fg" style={{ width: `${r.symmetry_score}%` }} />
                  </div>
                  <small>
                    {r.note} (Δx {r.horizontal_mismatch_pct}% · Δy {r.vertical_mismatch_pct}%)
                  </small>
                </div>
              ))}
            </div>

            <CalcAccordion calculation={sym.calculation} confidence={sym.confidence} defaultOpen />
          </div>
        </div>
      )}

      {/* 4. EYE & CANTHAL TILT TAB */}
      {activeTab === "eye_tilt" && (
        <div className="vs-split">
          <AnnotatedPhoto previewUrl={photos.frontPreview} mode="eye_tilt" geometry={geometry} />
          <div>
            <span className="vs-eyebrow">ROLL-CORRECTED EYE ANGLE</span>
            <h3 className="vs-sec-title">Canthal Tilt: {tilt.classification}</h3>
            <p className="vs-sec-sub">{tilt.explanation}</p>

            <CanthalTiltDiagramSvg />

            <div className="vs-tilt-kpis">
              <div className="vs-tilt-kpi">
                <span>Left Eye (Viewer)</span>
                <strong>{tilt.left_eye_deg > 0 ? "+" : ""}{tilt.left_eye_deg}°</strong>
                <small>{tilt.left_classification}</small>
              </div>
              <div className="vs-tilt-kpi">
                <span>Average Tilt</span>
                <strong>{tilt.average_deg > 0 ? "+" : ""}{tilt.average_deg}°</strong>
                <small>±{tilt.uncertainty_band_deg}° neutral band</small>
              </div>
              <div className="vs-tilt-kpi">
                <span>Right Eye (Viewer)</span>
                <strong>{tilt.right_eye_deg > 0 ? "+" : ""}{tilt.right_eye_deg}°</strong>
                <small>{tilt.right_classification}</small>
              </div>
            </div>

            <CalcAccordion calculation={tilt.calculation} confidence={tilt.confidence} defaultOpen />
          </div>
        </div>
      )}

      {/* 5. FACIAL PROPORTIONS TAB */}
      {activeTab === "proportions" && (
        <div className="vs-split">
          <AnnotatedPhoto previewUrl={photos.frontPreview} mode="proportions" geometry={geometry} />
          <div>
            <span className="vs-eyebrow">EDUCATIONAL GEOMETRY RATIOS</span>
            <h3 className="vs-sec-title">Five Facial Proportion Ratios</h3>
            <p className="vs-sec-sub">{prop.disclaimer}</p>

            <ProportionsDiagramSvg />

            {(prop.ratios || []).map((r) => (
              <article className="vs-ratio-card" key={r.id}>
                <div className="vs-ratio-head">
                  <div>
                    <h4>{r.name}</h4>
                    <code>{r.formula}</code>
                    <p style={{ margin: "8px 0 0", fontSize: 12.5, color: "#675959" }}>
                      {r.interpretation}
                    </p>
                  </div>
                  <div className="vs-ratio-num">
                    <strong>{r.actual_ratio}</strong>
                    <small>
                      vs {r.reference_ratio} ({r.difference_pct > 0 ? "+" : ""}
                      {r.difference_pct}%)
                    </small>
                  </div>
                </div>
                <CalcAccordion calculation={r.calculation} confidence={prop.confidence} />
              </article>
            ))}

            <div className="vs-note-banner">{prop.hairline_note}</div>

            {/* Optional Experimental Summary */}
            <div className="vs-exp-box">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10 }}>
                <div>
                  <strong style={{ fontSize: 13 }}>
                    Optional Experimental View: Geometric Balance Summary
                  </strong>
                  <p style={{ margin: "3px 0 0", fontSize: 11.5, color: "#766862" }}>
                    Purely a non-validated summary of symmetry and proportion consistency — never an attractiveness score.
                  </p>
                </div>
                <button
                  type="button"
                  className="vs-pill-btn"
                  onClick={() => setShowExperimental((p) => !p)}
                >
                  {showExperimental ? "Hide experimental view" : "Show experimental view"}
                </button>
              </div>
              {showExperimental && expBal.score_100 != null && (
                <div style={{ marginTop: 14, paddingTop: 12, borderTop: "1px dashed #d8bcc1", fontSize: 12 }}>
                  <strong>
                    {expBal.label}: {expBal.score_100}/100 (Experimental · Not Validated)
                  </strong>
                  <p style={{ margin: "6px 0" }}>
                    <code>{expBal.formula}</code>
                  </p>
                  <p style={{ margin: "6px 0", color: "#5e504e" }}>{expBal.interpretation}</p>
                  <p style={{ margin: "6px 0 0", color: "#7c5846" }}>
                    <strong>Limitations:</strong> {expBal.limitations}
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* 6. PERSONAL COLOR TAB */}
      {activeTab === "color" && (
        <ColorResultsView
          colorResult={colorAnalysis}
          previewUrl={photos.frontPreview}
          isSaved={isColorSaved}
          onSavePalette={() => onSaveColor(colorAnalysis)}
          onAnalyzeAgain={onNewUpload}
        />
      )}

      {/* 7. CELEBRITY MATCHES TAB */}
      {activeTab === "celebrities" && (
        <div>
          <span className="vs-eyebrow">DEMO REFERENCE PROFILES</span>
          <h3 className="vs-sec-title">Celebrity Reference Matches</h3>
          <p className="vs-sec-sub">
            Weighted similarity across your measured body shape, face shape, color
            season, undertone, depth, contrast, and chroma.
          </p>
          <ExpandedCelebrityMatchesSection
            matchesData={celebMatches}
            loading={matchesLoading}
            error={matchesError}
            onRecalculate={onRematchCelebrities}
          />
        </div>
      )}

      {/* 8. HAIRSTYLE, MAKEUP & OUTFITS TAB */}
      {activeTab === "styling" && (
        <div>
          <span className="vs-eyebrow">PERSONALIZED STYLING BLUEPRINT</span>
          <h3 className="vs-sec-title">Hairstyle, Makeup & Wardrobe Guide</h3>
          <p className="vs-sec-sub">{recommendations.summary}</p>

          {/* Hair */}
          <div className="vs-style-band">
            <div className="vs-style-photo">
              <img src={hairImg} alt="Editorial layered hairstyle inspiration" loading="lazy" />
            </div>
            <div>
              <h4 className="vs-serif" style={{ fontSize: 24, margin: "0 0 6px" }}>
                Hairstyle Recommendations
              </h4>
              <div className="vs-style-list">
                {(recommendations.hairstyle?.recommendations || []).map((item, idx) => (
                  <div className="vs-style-item" key={idx}>
                    <strong>{item.title}</strong>
                    <p>{item.detail}</p>
                    <small>Why: {item.why}</small>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Makeup */}
          <div className="vs-style-band">
            <div className="vs-style-photo">
              <img src={makeupImg} alt="Editorial minimalist makeup flatlay" loading="lazy" />
            </div>
            <div>
              <h4 className="vs-serif" style={{ fontSize: 24, margin: "0 0 6px" }}>
                Makeup Recommendations
              </h4>
              <div className="vs-style-list">
                <div className="vs-style-item">
                  <strong>Blush Placement</strong>
                  <p>{recommendations.makeup?.blush_placement?.detail}</p>
                  <small>Why: {recommendations.makeup?.blush_placement?.why}</small>
                </div>
                <div className="vs-style-item">
                  <strong>Eyeliner & Eye Framing</strong>
                  <p>{recommendations.makeup?.eyeliner?.detail}</p>
                  <small>Why: {recommendations.makeup?.eyeliner?.why}</small>
                </div>
                <div className="vs-style-item">
                  <strong>Brow Styling</strong>
                  <p>{recommendations.makeup?.brow_styling?.detail}</p>
                  <small>Why: {recommendations.makeup?.brow_styling?.why}</small>
                </div>
                {recommendations.makeup?.lip_shades?.length > 0 && (
                  <div className="vs-style-item">
                    <strong>Lip, Cheek & Eye Palette Shades</strong>
                    <div className="ca-mini-swatches">
                      {[
                        ...(recommendations.makeup?.lip_shades || []),
                        ...(recommendations.makeup?.blush_shades || []),
                        ...(recommendations.makeup?.eyeshadow_shades || []),
                      ].map((s, i) => (
                        <span className="ca-mini-swatch-pill" key={i}>
                          <i className="ca-dot" style={{ backgroundColor: s.hex }} />
                          <span>{s.name}</span>
                          <code>{s.hex}</code>
                        </span>
                      ))}
                    </div>
                    <small>Why: {recommendations.makeup?.palette_why}</small>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Clothing */}
          <div className="vs-style-band">
            <div className="vs-style-photo">
              <img src={outfitImg} alt="Editorial capsule wardrobe flatlay" loading="lazy" />
            </div>
            <div>
              <h4 className="vs-serif" style={{ fontSize: 24, margin: "0 0 6px" }}>
                Clothing, Necklines & Metals
              </h4>
              <div className="vs-style-list">
                <div className="vs-style-item">
                  <strong>Flattering Necklines</strong>
                  <p>{(recommendations.clothing?.necklines || []).join(" · ")}</p>
                  <small>Why: {recommendations.clothing?.neckline_why}</small>
                </div>
                <div className="vs-style-item">
                  <strong>Body & Silhouette Balance</strong>
                  <p>{recommendations.clothing?.silhouette}</p>
                  <small>Why: {recommendations.clothing?.silhouette_why}</small>
                </div>
                {recommendations.clothing?.metals?.length > 0 && (
                  <div className="vs-style-item">
                    <strong>Jewelry Metals</strong>
                    <div className="ca-mini-swatches">
                      {recommendations.clothing.metals.map((m) => (
                        <span className="ca-mini-swatch-pill" key={m.name}>
                          <i className="ca-dot" style={{ backgroundColor: m.hex }} />
                          <span>{m.name}</span>
                        </span>
                      ))}
                    </div>
                    <small>Why: {recommendations.clothing?.metal_why}</small>
                  </div>
                )}
              </div>
            </div>
          </div>

          <OutfitRecommendations
            preferences={preferences}
            bodyResult={bodyProfile}
            colorProfile={colorAnalysis}
          />
        </div>
      )}
    </div>
  );
}
