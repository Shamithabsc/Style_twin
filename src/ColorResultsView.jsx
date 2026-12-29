import { useState } from "react";
import {
  formatPaletteSummaryText,
  getContrastTextColor,
} from "./colorStorage";
import "./color-analysis.css";

function PhotoOverlayStage({ previewUrl, overlayRegions = [], showOverlay }) {
  if (!previewUrl) return null;

  return (
    <div className="ca-photo-stage">
      <img src={previewUrl} alt="Analyzed portrait for color sampling" />
      {showOverlay && overlayRegions.length > 0 && (
        <svg
          className="ca-overlay-svg"
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          {overlayRegions.map((region) => {
            if (region.type === "circle") {
              return (
                <circle
                  key={region.id}
                  cx={region.cx * 100}
                  cy={region.cy * 100}
                  r={Math.max(region.r * 100, 1.2)}
                  fill={region.hex}
                  fillOpacity="0.28"
                  stroke="#FFFFFF"
                  strokeWidth="0.45"
                />
              );
            }
            const pts = (region.points || [])
              .map(([x, y]) => `${x * 100},${y * 100}`)
              .join(" ");
            return (
              <polygon
                key={region.id}
                points={pts}
                fill={region.hex}
                fillOpacity="0.30"
                stroke="#FFFFFF"
                strokeWidth="0.4"
              />
            );
          })}
        </svg>
      )}
    </div>
  );
}

export function SavedPalettePanel({
  savedProfiles = [],
  onOpenProfile,
  onDeleteProfile,
  onStartNewAnalysis,
}) {
  return (
    <section className="ca-results">
      <div className="ca-section-header">
        <div>
          <span className="st-section-number">SAVED PALETTES</span>
          <h3>Your saved color profiles</h3>
          <p>
            Saved privately in your browser (localStorage) so you can revisit
            your seasonal palettes anytime on this device.
          </p>
        </div>
        {onStartNewAnalysis && (
          <button
            type="button"
            className="ca-btn primary"
            onClick={onStartNewAnalysis}
          >
            + Run new color analysis
          </button>
        )}
      </div>

      {savedProfiles.length === 0 ? (
        <div className="results-empty">
          No saved palettes yet. Complete a Personal Color Analysis and click{" "}
          <strong>Save palette</strong> to keep it here.
        </div>
      ) : (
        <div className="ca-saved-list">
          {savedProfiles.map((entry) => {
            const season = entry.result?.top_season;
            const features = entry.result?.extracted_features;
            return (
              <article className="ca-saved-item" key={entry.savedId}>
                <div className="ca-saved-info">
                  <h4>{season?.name || entry.label}</h4>
                  <small>
                    {features?.undertone || "—"} · {features?.depth || "—"} ·{" "}
                    {features?.chroma || "—"} · {features?.contrast || "—"} ·
                    Saved {new Date(entry.savedAt).toLocaleString()}
                  </small>
                  <div className="ca-saved-strip">
                    {(season?.palette || []).slice(0, 8).map((swatch) => (
                      <span
                        key={`${entry.savedId}-${swatch.hex}`}
                        style={{ backgroundColor: swatch.hex }}
                        title={`${swatch.name} (${swatch.hex})`}
                      />
                    ))}
                  </div>
                </div>
                <div className="ca-saved-actions">
                  <button
                    type="button"
                    className="ca-btn primary"
                    onClick={() => onOpenProfile(entry)}
                  >
                    Open palette
                  </button>
                  <button
                    type="button"
                    className="ca-btn"
                    onClick={() => onDeleteProfile(entry.savedId)}
                  >
                    Remove
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}

export default function ColorResultsView({
  colorResult,
  previewUrl = "",
  isSaved = false,
  onSavePalette,
  onAnalyzeAgain,
  onOpenFullDashboard,
  onSelectQuestionnaireEdit,
}) {
  const [showAllScores, setShowAllScores] = useState(false);
  const [showOverlay, setShowOverlay] = useState(true);
  const [toast, setToast] = useState("");

  if (!colorResult || !colorResult.top_season) return null;

  const features = colorResult.extracted_features || {};
  const season = colorResult.top_season;
  const alternatives = colorResult.alternatives || [];
  const allScores = colorResult.all_scores || [];
  const explanations = colorResult.explanations || {};
  const quality = colorResult.photo_quality || {};
  const sampled = colorResult.sampled_regions || {};
  const qInfluence = colorResult.questionnaire_influence || {};

  function showToast(message) {
    setToast(message);
    window.clearTimeout(window.__caToastTimer);
    window.__caToastTimer = window.setTimeout(() => setToast(""), 2000);
  }

  async function copyText(text, label) {
    try {
      await navigator.clipboard.writeText(text);
      showToast(label || `Copied ${text}`);
    } catch {
      showToast(`HEX: ${text}`);
    }
  }

  return (
    <section className="ca-results" aria-live="polite">
      <div className="ca-disclaimer-banner" role="note">
        <span className="ca-disclaimer-icon">!</span>
        <div>
          <strong>Estimate Notice — Rule-Based Photo Analysis</strong>
          {colorResult.disclaimer}
        </div>
      </div>

      {/* Hero season banner */}
      <article className="ca-hero-card">
        <div>
          <div className="ca-hero-meta">
            <span className="ca-badge">
              {features.seasonal_family || season.family} Family
            </span>
            <span className="ca-badge subtle">
              Borders {season.secondary_influence}
            </span>
            <span className="ca-badge subtle">
              Confidence: {quality.confidence_level || "Moderate"}
            </span>
          </div>

          <h2>{season.name}</h2>
          <p className="ca-hero-tagline">{season.tagline}</p>
          <p className="ca-hero-description">{season.description}</p>

          <div className="ca-hero-strip" aria-label="Top palette preview">
            {(season.palette || []).slice(0, 8).map((swatch) => (
              <span
                key={swatch.hex}
                style={{ backgroundColor: swatch.hex }}
                title={`${swatch.name} ${swatch.hex}`}
              />
            ))}
          </div>

          <div className="ca-hero-actions">
            {onSavePalette && (
              <button
                type="button"
                className={`ca-btn ${isSaved ? "saved" : "primary"}`}
                onClick={onSavePalette}
              >
                {isSaved ? "✓ Saved to your palettes" : "Save this palette"}
              </button>
            )}
            <button
              type="button"
              className="ca-btn"
              onClick={() =>
                copyText(
                  formatPaletteSummaryText(colorResult),
                  "Copied palette summary!"
                )
              }
            >
              Copy summary
            </button>
            {onSelectQuestionnaireEdit && (
              <button
                type="button"
                className="ca-btn"
                onClick={onSelectQuestionnaireEdit}
              >
                Adjust answers & re-score
              </button>
            )}
            {onAnalyzeAgain && (
              <button type="button" className="ca-btn" onClick={onAnalyzeAgain}>
                Try another photo
              </button>
            )}
            {onOpenFullDashboard && (
              <button
                type="button"
                className="ca-btn"
                onClick={onOpenFullDashboard}
              >
                View full Style Twin profile →
              </button>
            )}
          </div>
        </div>

        <aside className="ca-score-ring-card">
          <div className="ca-score-big">
            {season.score}
            <small>/100</small>
          </div>
          <span className="ca-score-label">Palette Match Score</span>
          <p className="ca-score-sub">
            Weighted transparent score: Undertone 35% · Depth 25% · Chroma 20% ·
            Contrast 20%.
          </p>
          {season.match_notes?.length > 0 && (
            <p className="ca-score-sub" style={{ marginTop: 8 }}>
              <strong>Key alignment:</strong> {season.match_notes.join(" · ")}
            </p>
          )}
        </aside>
      </article>

      {/* Photo quality check */}
      {quality.white_balance_status && (
        <div className="ca-quality-card">
          <div className="ca-quality-top">
            <span>
              <strong>Lighting check:</strong> {quality.white_balance_status}
            </span>
            <span>
              <strong>Skin L*:</strong> {quality.skin_brightness_L}
            </span>
            <span>
              <strong>Resolution:</strong> {quality.resolution}
            </span>
            <span>
              <strong>Method:</strong> Rule-based CIE LAB + MediaPipe
            </span>
          </div>
          {quality.warnings?.length > 0 && (
            <ul className="ca-quality-warnings">
              {quality.warnings.map((warning, idx) => (
                <li key={idx}>{warning}</li>
              ))}
            </ul>
          )}
        </div>
      )}

      {/* Core Traits */}
      <section className="ca-section">
        <div className="ca-section-header">
          <div>
            <span className="st-section-number">COLOR DIMENSIONS</span>
            <h3>Your estimated feature profile</h3>
            <p>
              Each dimension blends MediaPipe facial region colors with any
              questionnaire cues you chose to share.
            </p>
          </div>
        </div>

        <div className="ca-traits-grid">
          <article className="ca-trait-card">
            <span>Undertone</span>
            <strong>{features.undertone}</strong>
            <small>
              Temp {features.metrics?.temperature_axis >= 0 ? "+" : ""}
              {features.metrics?.temperature_axis} · Olive{" "}
              {features.metrics?.olive_signal_pct}%
            </small>
          </article>
          <article className="ca-trait-card">
            <span>Season Family</span>
            <strong>{features.seasonal_family}</strong>
            <small>Subseason: {features.subseason}</small>
          </article>
          <article className="ca-trait-card">
            <span>Color Depth</span>
            <strong>{features.depth}</strong>
            <small>
              Score {features.metrics?.depth_score_100}/100 · ITA°{" "}
              {features.metrics?.skin_ita_angle}
            </small>
          </article>
          <article className="ca-trait-card">
            <span>Chroma</span>
            <strong>{features.chroma}</strong>
            <small>Clarity score {features.metrics?.chroma_score_100}/100</small>
          </article>
          <article className="ca-trait-card">
            <span>Contrast</span>
            <strong>{features.contrast}</strong>
            <small>
              Gap score {features.metrics?.contrast_score_100}/100
            </small>
          </article>
        </div>

        <div className="ca-explanation-grid">
          <div className="ca-explanation-item">
            <strong>Why {features.undertone}?</strong>
            {explanations.undertone}
          </div>
          <div className="ca-explanation-item">
            <strong>Why {features.depth} Depth?</strong>
            {explanations.depth}
          </div>
          <div className="ca-explanation-item">
            <strong>Why {features.chroma}?</strong>
            {explanations.chroma}
          </div>
          <div className="ca-explanation-item">
            <strong>Why {features.contrast} Contrast?</strong>
            {explanations.contrast}
          </div>
        </div>

        <div className="ca-explanation-item" style={{ marginTop: 10 }}>
          <strong>Why {season.name}?</strong>
          {explanations.season}
          {qInfluence.used_answers ? (
            <span>
              {" "}
              (Photo undertone weight: {qInfluence.photo_temp_weight_pct}%,
              balanced with your guided questionnaire responses.)
            </span>
          ) : (
            <span>
              {" "}
              (Based on photo colors only—adding questionnaire answers can
              offset lighting bias.)
            </span>
          )}
        </div>
      </section>

      {/* Extracted Facial Regions */}
      {sampled.regions?.length > 0 && (
        <section className="ca-section">
          <div className="ca-section-header">
            <div>
              <span className="st-section-number">MEDIAPIPE LANDMARKS</span>
              <h3>Extracted color regions</h3>
              <p>
                Click any sampled swatch to copy its HEX code. Glare and deep
                shadow pixels are trimmed automatically.
              </p>
            </div>
            {previewUrl && (
              <button
                type="button"
                className={`ca-toggle-btn ${showOverlay ? "active" : ""}`}
                onClick={() => setShowOverlay((prev) => !prev)}
              >
                {showOverlay ? "Hide landmark overlay" : "Show landmark overlay"}
              </button>
            )}
          </div>

          <div
            className={previewUrl ? "ca-regions-layout" : ""}
            style={previewUrl ? undefined : { display: "block" }}
          >
            {previewUrl && (
              <PhotoOverlayStage
                previewUrl={previewUrl}
                overlayRegions={colorResult.overlay_regions || []}
                showOverlay={showOverlay}
              />
            )}

            <div className="ca-region-swatches">
              {sampled.combined_skin && (
                <button
                  type="button"
                  className="ca-region-chip"
                  onClick={() => copyText(sampled.combined_skin.hex)}
                >
                  <span
                    className="ca-region-dot"
                    style={{ backgroundColor: sampled.combined_skin.hex }}
                  />
                  <span>
                    <strong>Overall Skin</strong>
                    <small>{sampled.combined_skin.hex}</small>
                  </span>
                </button>
              )}
              {sampled.regions.map((region) => (
                <button
                  type="button"
                  className="ca-region-chip"
                  key={region.label}
                  onClick={() => copyText(region.hex)}
                >
                  <span
                    className="ca-region-dot"
                    style={{ backgroundColor: region.hex }}
                  />
                  <span>
                    <strong>{region.label}</strong>
                    <small>{region.hex}</small>
                  </span>
                </button>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Clothing Color Palette Cards */}
      <section className="ca-section">
        <div className="ca-section-header">
          <div>
            <span className="st-section-number">YOUR SIGNATURE PALETTE</span>
            <h3>Personalized clothing colors</h3>
            <p>
              Tap any color card to copy its HEX code for shopping or styling
              moodboards.
            </p>
          </div>
        </div>

        <div className="ca-swatch-grid">
          {(season.palette || []).map((swatch) => {
            const textColor = getContrastTextColor(swatch.hex);
            return (
              <button
                type="button"
                className="ca-swatch-card"
                key={swatch.hex}
                onClick={() => copyText(swatch.hex, `Copied ${swatch.name} (${swatch.hex})`)}
              >
                <div
                  className="ca-swatch-color"
                  style={{ backgroundColor: swatch.hex, color: textColor }}
                >
                  <span className="ca-swatch-role">{swatch.role}</span>
                </div>
                <div className="ca-swatch-info">
                  <strong>{swatch.name}</strong>
                  <code>{swatch.hex}</code>
                </div>
              </button>
            );
          })}
        </div>

        {season.reference_swatches?.length > 0 && (
          <>
            <div className="ca-section-header" style={{ marginTop: 24 }}>
              <div>
                <h3 style={{ fontSize: 20 }}>
                  Workbook reference swatches ({season.palette_status || "Illustrative palette"})
                </h3>
                <p>
                  Loaded directly from <code>Season_Palette_Reference</code> in{" "}
                  <code>celebrity_measurements_expanded_demo.xlsx</code> for{" "}
                  {season.name}. Tap to copy HEX.
                </p>
              </div>
            </div>
            <div className="ca-excel-ref-grid">
              {season.reference_swatches.map((sw, idx) => (
                <button
                  type="button"
                  className="ca-excel-swatch"
                  key={`ref-${sw.color_hex}-${idx}`}
                  onClick={() =>
                    copyText(sw.color_hex, `Copied ${sw.color_hex} (${sw.color_role})`)
                  }
                >
                  <div
                    className="ca-excel-swatch-fill"
                    style={{ backgroundColor: sw.color_hex }}
                  />
                  <div className="ca-excel-swatch-meta">
                    <strong>{sw.color_role}</strong>
                    <code>{sw.color_hex}</code>
                  </div>
                </button>
              ))}
            </div>
          </>
        )}

        <div className="ca-section-header" style={{ marginTop: 24 }}>
          <div>
            <h3 style={{ fontSize: 20 }}>Core wardrobe neutrals</h3>
            <p>
              Use these as your base for coats, trousers, bags, and everyday
              basics.
            </p>
          </div>
        </div>

        <div className="ca-swatch-grid compact">
          {(season.neutrals || []).map((swatch) => {
            const textColor = getContrastTextColor(swatch.hex);
            return (
              <button
                type="button"
                className="ca-swatch-card"
                key={`neutral-${swatch.hex}`}
                onClick={() => copyText(swatch.hex, `Copied ${swatch.name} (${swatch.hex})`)}
              >
                <div
                  className="ca-swatch-color"
                  style={{ backgroundColor: swatch.hex, color: textColor }}
                />
                <div className="ca-swatch-info">
                  <strong>{swatch.name}</strong>
                  <code>{swatch.hex}</code>
                </div>
              </button>
            );
          })}
        </div>

        {season.avoid_colors?.length > 0 && (
          <>
            <div className="ca-section-header" style={{ marginTop: 24 }}>
              <div>
                <h3 style={{ fontSize: 20 }}>Shades to approach carefully</h3>
                <p>
                  You can always wear any color you love—these simply tend to
                  contrast with your estimated palette harmony near the face.
                </p>
              </div>
            </div>
            <div className="ca-avoid-grid">
              {season.avoid_colors.map((item) => (
                <div className="ca-avoid-card" key={item.name}>
                  <span
                    className="ca-avoid-dot"
                    style={{ backgroundColor: item.hex }}
                  />
                  <div>
                    <strong>{item.name}</strong>
                    <code>{item.hex}</code>
                    <p>{item.reason}</p>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </section>

      {/* Beauty, Metals, Hair & Outfit Pairings */}
      <section className="ca-section">
        <div className="ca-section-header">
          <div>
            <span className="st-section-number">PERSONALIZED STYLING</span>
            <h3>Metals, makeup, hair & outfit directions</h3>
            <p>
              Each recommendation ties directly back to your estimated
              undertone, depth, chroma, and contrast.
            </p>
          </div>
        </div>

        <div className="ca-rec-grid">
          <article className="ca-rec-card">
            <h4>Jewelry Metals</h4>
            <span className="ca-makeup-sublabel">Best matches</span>
            <div className="ca-mini-swatches">
              {(season.metals?.recommended || []).map((metal) => (
                <button
                  type="button"
                  className="ca-mini-swatch-pill"
                  key={metal.name}
                  onClick={() => copyText(metal.hex)}
                >
                  <span
                    className="ca-dot"
                    style={{ backgroundColor: metal.hex }}
                  />
                  <span>{metal.name}</span>
                </button>
              ))}
            </div>
            {season.metals?.avoid?.length > 0 && (
              <p>
                <strong>Less harmonious:</strong>{" "}
                {season.metals.avoid.join(", ")}
              </p>
            )}
            <p>{season.metals?.explanation}</p>
          </article>

          <article className="ca-rec-card">
            <h4>Outfit Color Pairings</h4>
            <p>
              Easy combinations built directly from your {season.name} palette:
            </p>
            <ul className="ca-pairing-list">
              {(season.outfit_pairings || []).map((pairing, idx) => (
                <li key={idx}>{pairing}</li>
              ))}
            </ul>
          </article>

          <article className="ca-rec-card">
            <h4>Makeup Shades</h4>

            <span className="ca-makeup-sublabel">Lipstick</span>
            <div className="ca-mini-swatches">
              {(season.makeup?.lipstick || []).map((item) => (
                <button
                  type="button"
                  className="ca-mini-swatch-pill"
                  key={item.name}
                  onClick={() => copyText(item.hex, `Copied ${item.name} (${item.hex})`)}
                >
                  <span
                    className="ca-dot"
                    style={{ backgroundColor: item.hex }}
                  />
                  <span>{item.name}</span>
                  <code>{item.hex}</code>
                </button>
              ))}
            </div>

            <span className="ca-makeup-sublabel">Blush</span>
            <div className="ca-mini-swatches">
              {(season.makeup?.blush || []).map((item) => (
                <button
                  type="button"
                  className="ca-mini-swatch-pill"
                  key={item.name}
                  onClick={() => copyText(item.hex, `Copied ${item.name} (${item.hex})`)}
                >
                  <span
                    className="ca-dot"
                    style={{ backgroundColor: item.hex }}
                  />
                  <span>{item.name}</span>
                  <code>{item.hex}</code>
                </button>
              ))}
            </div>

            <span className="ca-makeup-sublabel">Eyeshadow</span>
            <div className="ca-mini-swatches">
              {(season.makeup?.eyeshadow || []).map((item) => (
                <button
                  type="button"
                  className="ca-mini-swatch-pill"
                  key={item.name}
                  onClick={() => copyText(item.hex, `Copied ${item.name} (${item.hex})`)}
                >
                  <span
                    className="ca-dot"
                    style={{ backgroundColor: item.hex }}
                  />
                  <span>{item.name}</span>
                  <code>{item.hex}</code>
                </button>
              ))}
            </div>

            <p>
              <strong>Liner & mascara:</strong>{" "}
              {season.makeup?.eyeliner_mascara}
            </p>
            <p>
              <strong>Finish:</strong> {season.makeup?.finish}
            </p>
            <p>{season.makeup?.explanation}</p>
          </article>

          <article className="ca-rec-card">
            <h4>Hair Color Directions</h4>
            <div className="ca-hair-list">
              {(season.hair_colors?.directions || []).map((dir) => (
                <div className="ca-hair-item" key={dir.name}>
                  <span
                    className="ca-hair-dot"
                    style={{ backgroundColor: dir.hex }}
                  />
                  <div>
                    <strong>{dir.name}</strong>
                    <small>{dir.note}</small>
                  </div>
                </div>
              ))}
            </div>
            <p>{season.hair_colors?.explanation}</p>
          </article>
        </div>
      </section>

      {/* Two Close Alternative Seasons */}
      {alternatives.length > 0 && (
        <section className="ca-section">
          <div className="ca-section-header">
            <div>
              <span className="st-section-number">CLOSE ALTERNATIVES</span>
              <h3>Two neighboring seasons to explore</h3>
              <p>
                Because photo lighting can nudge borderline traits, comparing
                your top match with these runner-up palettes is great practice.
              </p>
            </div>
          </div>

          <div className="ca-alt-grid">
            {alternatives.map((alt) => (
              <article className="ca-alt-card" key={alt.id}>
                <div className="ca-alt-top">
                  <div>
                    <span className="ca-badge subtle">{alt.family}</span>
                    <h4>{alt.name}</h4>
                  </div>
                  <div className="ca-alt-score">
                    <strong>{alt.score}</strong>
                    <small>−{alt.score_gap} pts</small>
                  </div>
                </div>
                <p>{alt.why_close}</p>
                <div className="ca-alt-swatches">
                  {(alt.sample_swatches || []).map((swatch) => (
                    <span
                      key={`${alt.id}-${swatch.hex}`}
                      style={{ backgroundColor: swatch.hex }}
                      title={`${swatch.name} (${swatch.hex})`}
                    />
                  ))}
                </div>
              </article>
            ))}
          </div>
        </section>
      )}

      {/* Transparent 12-Season Scoring Breakdown */}
      {allScores.length > 0 && (
        <section className="ca-section">
          <div className="ca-section-header">
            <div>
              <span className="st-section-number">TRANSPARENT SCORING</span>
              <h3>How all 12 seasons ranked</h3>
              <p>
                No black-box magic: inspect the exact weighted points awarded
                for each seasonal palette.
              </p>
            </div>
            <button
              type="button"
              className="ca-scores-toggle"
              onClick={() => setShowAllScores((prev) => !prev)}
            >
              {showAllScores
                ? "Hide full 12-season table"
                : "Show all 12 season scores"}
            </button>
          </div>

          {showAllScores && (
            <div className="ca-scores-table-wrap">
              <table className="ca-scores-table">
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Subseason</th>
                    <th>Total</th>
                    <th>Undertone (/35)</th>
                    <th>Depth (/25)</th>
                    <th>Chroma (/20)</th>
                    <th>Contrast (/20)</th>
                  </tr>
                </thead>
                <tbody>
                  {allScores.map((item, idx) => (
                    <tr
                      key={item.id}
                      className={idx === 0 ? "top-row" : undefined}
                    >
                      <td>{idx + 1}</td>
                      <td>
                        {item.name}
                        {idx === 0 ? " ★" : ""}
                      </td>
                      <td>
                        <span className="ca-bar-track">
                          <span
                            className="ca-bar-fill"
                            style={{ width: `${item.total_score}%` }}
                          />
                        </span>
                        {item.total_score}
                      </td>
                      <td>{item.breakdown.undertone_score}</td>
                      <td>{item.breakdown.depth_score}</td>
                      <td>{item.breakdown.chroma_score}</td>
                      <td>{item.breakdown.contrast_score}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {toast && (
        <div className="ca-copy-toast" role="status">
          {toast}
        </div>
      )}
    </section>
  );
}
