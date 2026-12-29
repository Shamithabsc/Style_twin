import { useEffect, useState } from "react";
import "./celebrity-matches.css";

const API_BASE = import.meta.env.VITE_API_URL;

const WEIGHT_LABELS = [
  ["body_shape", "Body shape"],
  ["body_proportions", "Proportions"],
  ["face_shape", "Face shape"],
  ["season_family", "Color season"],
  ["undertone", "Undertone"],
  ["skin_depth", "Skin depth"],
  ["contrast_chroma", "Contrast/Chroma"],
  ["hair", "Hair"],
];

const DEFAULT_WEIGHTS = {
  body_shape: 18,
  body_proportions: 24,
  face_shape: 12,
  season_family: 12,
  undertone: 12,
  skin_depth: 8,
  contrast_chroma: 8,
  hair: 6,
};

function getInitials(name = "") {
  return name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() || "")
    .join("");
}

export function CelebrityProfileCard({ profile, showScore = true }) {
  const palette = profile.palette_hexes_demo || [];
  const tags = profile.aesthetic_tags_demo || [];

  return (
    <article className="cm-card">
      <div className="cm-card-head">
        <div className="cm-avatar" aria-hidden="true">
          {profile.image_url ? (
            <img src={profile.image_url} alt={profile.name} />
          ) : (
            getInitials(profile.name)
          )}
        </div>
        <div className="cm-name-block">
          <h4>{profile.name}</h4>
          <div className="cm-meta-line">
            {profile.height_cm ? `${profile.height_cm} cm · ` : ""}
            {profile.measurement_confidence
              ? `Measurements: ${profile.measurement_confidence} conf.`
              : "Reference profile"}
          </div>
        </div>
        {showScore && profile.similarity_score != null && (
          <div className="cm-score-box">
            <strong>{profile.similarity_score}%</strong>
            <small>
              Ref. score
              {profile.coverage_pct != null ? ` · ${profile.coverage_pct}% cov.` : ""}
            </small>
          </div>
        )}
      </div>

      <div className="cm-attrs">
        <div className="cm-attr">
          <span>Body Shape</span>
          <strong>{profile.body_shape_label || "—"}</strong>
        </div>
        <div className="cm-attr">
          <span>Face Shape (Demo)</span>
          <strong>{profile.face_shape_demo || "—"}</strong>
        </div>
        <div className="cm-attr">
          <span>Season Type (Demo)</span>
          <strong>{profile.seasonal_color_type_demo || "—"}</strong>
        </div>
        <div className="cm-attr">
          <span>Undertone / Depth (Demo)</span>
          <strong>
            {profile.skin_undertone_demo || "—"}
            {profile.skin_depth_demo ? ` · ${profile.skin_depth_demo}` : ""}
          </strong>
        </div>
        <div className="cm-attr">
          <span>Contrast / Chroma (Demo)</span>
          <strong>
            {profile.contrast_level_demo || "—"} / {profile.chroma_demo || "—"}
          </strong>
        </div>
        <div className="cm-attr">
          <span>Hair / Metal (Demo)</span>
          <strong>
            {profile.hair_color_demo || "—"}
            {profile.hair_texture_demo ? ` (${profile.hair_texture_demo})` : ""}
            {profile.jewelry_metal_demo ? ` · ${profile.jewelry_metal_demo}` : ""}
          </strong>
        </div>
      </div>

      {(profile.matching_attributes?.length > 0 ||
        profile.partial_attributes?.length > 0) && (
        <div className="cm-chips">
          {(profile.matching_attributes || []).map((attr, idx) => (
            <span className="cm-chip" key={`m-${idx}`}>
              ✓ {attr}
            </span>
          ))}
          {(profile.partial_attributes || []).slice(0, 2).map((attr, idx) => (
            <span className="cm-chip partial" key={`p-${idx}`}>
              ~ {attr}
            </span>
          ))}
        </div>
      )}

      {profile.explanation && (
        <p className="cm-explanation">{profile.explanation}</p>
      )}

      {tags.length > 0 && (
        <div className="cm-chips">
          {tags.map((tag, idx) => (
            <span className="cm-chip partial" key={`t-${idx}`}>
              {tag}
            </span>
          ))}
        </div>
      )}

      {palette.length > 0 && (
        <div
          className="cm-palette-strip"
          title="Illustrative demo palette swatches"
        >
          {palette.map((hex, idx) => (
            <span key={`${profile.id}-${idx}`} style={{ backgroundColor: hex }} title={hex} />
          ))}
        </div>
      )}

      <div className="cm-provenance">
        <span className="cm-demo-badge">
          Demo placeholder attributes · Review needed: {profile.data_review_needed || "Yes"}
        </span>
        {profile.measurement_source && (
          <span>Source: {profile.measurement_source.replace(/^https?:\/\//, "")}</span>
        )}
      </div>
    </article>
  );
}

export function ExpandedCelebrityMatchesSection({
  matchesData,
  loading = false,
  error = "",
  onRecalculate,
}) {
  const [showWeights, setShowWeights] = useState(false);
  const [weights, setWeights] = useState(
    matchesData?.weights_used || DEFAULT_WEIGHTS
  );

  useEffect(() => {
    if (matchesData?.weights_used) {
      setWeights(matchesData.weights_used);
    }
  }, [matchesData?.weights_used]);

  const matches = matchesData?.matches || [];
  const inputs = matchesData?.compared_user_inputs || [];

  function handleWeightChange(key, value) {
    setWeights((prev) => ({ ...prev, [key]: Number(value) }));
  }

  return (
    <div>
      {matchesData?.demo_disclaimer && (
        <div className="cm-disclaimer" role="note">
          <span className="cm-disclaimer-dot">!</span>
          <div>
            <strong>Synthetic Demo Attributes Notice</strong>
            {matchesData.demo_disclaimer}
          </div>
        </div>
      )}

      <div className="cm-toolbar">
        <div className="cm-inputs-summary">
          {inputs.length > 0 ? (
            <>
              <span style={{ alignSelf: "center" }}>Compared on:</span>
              {inputs.map((inp) => (
                <span className="cm-input-tag" key={inp}>
                  {inp.replaceAll("_", " ")}
                </span>
              ))}
            </>
          ) : (
            <span>Complete measurements, face analysis, or color analysis to match.</span>
          )}
        </div>

        {onRecalculate && (
          <button
            type="button"
            className="ca-btn"
            onClick={() => setShowWeights((prev) => !prev)}
          >
            {showWeights ? "Hide weights" : "Customize weights"}
          </button>
        )}
      </div>

      {showWeights && onRecalculate && (
        <div className="cm-weights-panel">
          <strong style={{ fontSize: 12 }}>
            Adjust matching weights (normalized across available inputs)
          </strong>
          <div className="cm-weights-grid">
            {WEIGHT_LABELS.map(([key, label]) => (
              <div className="cm-weight-control" key={key}>
                <label htmlFor={`w-${key}`}>
                  <span>{label}</span>
                  <span>{weights[key] ?? 0}</span>
                </label>
                <input
                  id={`w-${key}`}
                  type="range"
                  min="0"
                  max="40"
                  step="2"
                  value={weights[key] ?? 0}
                  onChange={(e) => handleWeightChange(key, e.target.value)}
                />
              </div>
            ))}
          </div>
          <div className="ca-action-row" style={{ marginTop: 12 }}>
            <button
              type="button"
              className="ca-btn primary"
              disabled={loading}
              onClick={() => onRecalculate(weights)}
            >
              {loading ? "Updating matches..." : "Apply weights & rematch"}
            </button>
            <button
              type="button"
              className="ca-btn"
              onClick={() => {
                setWeights(DEFAULT_WEIGHTS);
                onRecalculate(DEFAULT_WEIGHTS);
              }}
            >
              Reset defaults
            </button>
          </div>
        </div>
      )}

      {error && (
        <div className="st-error" role="alert">
          {error}
        </div>
      )}

      {loading ? (
        <p className="results-empty">Calculating weighted reference matches...</p>
      ) : matches.length > 0 ? (
        <>
          <div className="cm-grid">
            {matches.map((match) => (
              <CelebrityProfileCard key={match.id} profile={match} showScore />
            ))}
          </div>
          {matchesData?.note && (
            <p className="results-note" style={{ marginTop: 12 }}>
              {matchesData.note}
            </p>
          )}
        </>
      ) : (
        <p className="results-empty">
          No matches are available yet. Add body measurements, face analysis, or
          personal color analysis results to compute reference matches from the
          expanded dataset.
        </p>
      )}
    </div>
  );
}

export function CelebrityDirectoryPanel({ onBack }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filters, setFilters] = useState({
    search: "",
    season_family: "",
    body_shape: "",
    undertone: "",
  });

  useEffect(() => {
    const controller = new AbortController();
    async function loadProfiles() {
      setLoading(true);
      setError("");
      try {
        const params = new URLSearchParams();
        if (filters.search.trim()) params.set("search", filters.search.trim());
        if (filters.season_family) params.set("season_family", filters.season_family);
        if (filters.body_shape) params.set("body_shape", filters.body_shape);
        if (filters.undertone) params.set("undertone", filters.undertone);

        const url = `${API_BASE}/celebrity-profiles${params.toString() ? `?${params}` : ""}`;
        const res = await fetch(url, { signal: controller.signal });
        const json = await res.json();
        if (!res.ok) {
          throw new Error(json.detail || "Unable to load celebrity profiles.");
        }
        setData(json);
      } catch (err) {
        if (err.name !== "AbortError") {
          setError(
            err.message ||
              "Could not connect to FastAPI on port 8000 to load demo profiles."
          );
        }
      } finally {
        setLoading(false);
      }
    }
    loadProfiles();
    return () => controller.abort();
  }, [filters]);

  return (
    <section className="st-panel st-panel-wide">
      <div className="st-panel-heading">
        <span className="st-section-number">REFERENCE DATASET · DEMO</span>
        <h2>Explore reference celebrity profiles.</h2>
        <p>
          Loaded live from{" "}
          <code>celebrity_measurements_expanded_demo.xlsx</code> via FastAPI (
          {data?.total_available ?? "—"} total rows;{" "}
          {data?.original_row_count ?? "—"} original measurement rows preserved).
        </p>
      </div>

      {data?.demo_disclaimer && (
        <div className="cm-disclaimer" role="note">
          <span className="cm-disclaimer-dot">!</span>
          <div>
            <strong>Synthetic Demo Attributes — Not Verified Facts</strong>
            {data.demo_disclaimer}
          </div>
        </div>
      )}

      <div className="cm-filters">
        <input
          type="text"
          placeholder="Search by name..."
          value={filters.search}
          onChange={(e) => setFilters((p) => ({ ...p, search: e.target.value }))}
        />
        <select
          aria-label="Filter by season family"
          value={filters.season_family}
          onChange={(e) =>
            setFilters((p) => ({ ...p, season_family: e.target.value }))
          }
        >
          <option value="">All seasons</option>
          <option value="Spring">Spring</option>
          <option value="Summer">Summer</option>
          <option value="Autumn">Autumn</option>
          <option value="Winter">Winter</option>
        </select>
        <select
          aria-label="Filter by body shape"
          value={filters.body_shape}
          onChange={(e) =>
            setFilters((p) => ({ ...p, body_shape: e.target.value }))
          }
        >
          <option value="">All body shapes</option>
          <option value="Hourglass">Hourglass</option>
          <option value="Pear">Pear / Triangle</option>
          <option value="Rectangle">Rectangle / Column</option>
          <option value="Inverted Triangle">Inverted Triangle</option>
          <option value="Apple">Apple (O Shape)</option>
        </select>
        <select
          aria-label="Filter by undertone"
          value={filters.undertone}
          onChange={(e) =>
            setFilters((p) => ({ ...p, undertone: e.target.value }))
          }
        >
          <option value="">All undertones</option>
          <option value="Warm">Warm</option>
          <option value="Warm-Neutral">Warm-Neutral</option>
          <option value="Cool">Cool</option>
          <option value="Cool-Neutral">Cool-Neutral</option>
        </select>
      </div>

      {error && (
        <div className="st-error" role="alert">
          {error}
        </div>
      )}

      {loading ? (
        <p className="results-empty">Loading reference dataset from backend...</p>
      ) : data?.profiles?.length > 0 ? (
        <div className="cm-grid">
          {data.profiles.map((profile) => (
            <CelebrityProfileCard
              key={profile.id}
              profile={profile}
              showScore={false}
            />
          ))}
        </div>
      ) : (
        <p className="results-empty">
          No reference profiles match those filters. Try clearing a filter.
        </p>
      )}

      {onBack && (
        <button
          type="button"
          className="st-secondary-button"
          onClick={onBack}
          style={{ marginTop: 22 }}
        >
          ← Back to style profile
        </button>
      )}
    </section>
  );
}
