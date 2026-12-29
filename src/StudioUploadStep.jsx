import { useState } from "react";

const DEFAULT_Q = {
  vein_color: "unsure",
  jewelry_pref: "unsure",
  sun_reaction: "unsure",
  natural_hair: "unsure",
  eye_color: "unsure",
  best_clothing_temp: "unsure",
  clarity_pref: "unsure",
  preferred_depth: "unsure",
  undertone_guess: "unsure",
  photo_lighting: "natural_daylight",
  wearing_makeup: "no",
};

function PhotoSlotCard({
  id,
  title,
  tag,
  isPrimary = false,
  hint,
  preview,
  onSelect,
  onRemove,
}) {
  const [zoom, setZoom] = useState(1);
  const [panY, setPanY] = useState(50);

  return (
    <div className={`vs-slot-card ${isPrimary ? "primary" : ""}`}>
      <div className="vs-slot-head">
        <strong>{title}</strong>
        <span className={`vs-slot-tag ${isPrimary ? "" : "opt"}`}>{tag}</span>
      </div>

      {preview ? (
        <>
          <div className="vs-preview-crop">
            <img
              src={preview}
              alt={`${title} preview`}
              style={{
                transform: `scale(${zoom})`,
                objectPosition: `50% ${panY}%`,
              }}
            />
          </div>
          <div className="vs-slot-controls">
            <label>
              Zoom
              <input
                type="range"
                min="1"
                max="1.8"
                step="0.05"
                value={zoom}
                onChange={(e) => setZoom(Number(e.target.value))}
              />
            </label>
            <label>
              Pan
              <input
                type="range"
                min="0"
                max="100"
                step="2"
                value={panY}
                onChange={(e) => setPanY(Number(e.target.value))}
              />
            </label>
            <label className="vs-link-btn" style={{ cursor: "pointer", flex: "0 0 auto" }}>
              Replace
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                style={{ display: "none" }}
                onChange={onSelect}
              />
            </label>
            <button
              type="button"
              className="vs-link-btn danger"
              onClick={() => {
                setZoom(1);
                setPanY(50);
                onRemove();
              }}
            >
              Remove
            </button>
          </div>
        </>
      ) : (
        <label className="vs-dropzone" htmlFor={id}>
          <span className="vs-drop-icon">↑</span>
          <strong>Click to upload photo</strong>
          <small>{hint}</small>
          <small>JPG, PNG, or WEBP · Max 10 MB</small>
          <input
            id={id}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={onSelect}
          />
        </label>
      )}
    </div>
  );
}

export default function StudioUploadStep({
  onAnalyzeComplete,
  onBack,
  initialPreferences,
}) {
  const [frontPhoto, setFrontPhoto] = useState(null);
  const [frontPreview, setFrontPreview] = useState("");
  const [sidePhoto, setSidePhoto] = useState(null);
  const [sidePreview, setSidePreview] = useState("");
  const [bodyPhoto, setBodyPhoto] = useState(null);
  const [bodyPreview, setBodyPreview] = useState("");

  const [openDrawer, setOpenDrawer] = useState(""); // "prefs" | "body" | "color"
  const [unit, setUnit] = useState("cm");
  const [measurements, setMeasurements] = useState({
    bust: "",
    waist: "",
    hips: "",
    height: "",
    shoulder: "",
    torso: "",
    inseam: "",
  });
  const [prefs, setPrefs] = useState({
    aesthetic: initialPreferences?.aesthetic || "Help me discover",
    occasion: initialPreferences?.occasion || "Everyday wear",
    budget: initialPreferences?.budget || "Affordable",
    hair_texture: "",
    hair: initialPreferences?.hair || "Recommend for me",
    makeup: initialPreferences?.makeup || "Natural",
  });
  const [questionnaire, setQuestionnaire] = useState(DEFAULT_Q);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function validateAndPick(file, setFile, setPrev, event) {
    setError("");
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setError("Please choose a JPG, PNG, or WEBP image.");
      event.target.value = "";
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setError("Each image must be smaller than 10 MB.");
      event.target.value = "";
      return;
    }
    setFile(file);
    setPrev(URL.createObjectURL(file));
  }

  function toCm(val) {
    if (!val || val === "") return null;
    const n = Number(val);
    if (!Number.isFinite(n) || n <= 0) return null;
    return unit === "in" ? n * 2.54 : n;
  }

  async function runStudioAnalysis() {
    if (!frontPhoto) {
      setError("Upload a clear front-facing portrait first to run geometry and color analysis.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("photo", frontPhoto);
      formData.append("questionnaire", JSON.stringify(questionnaire));
      formData.append("preferences", JSON.stringify(prefs));

      const mPayload = {};
      const bust = toCm(measurements.bust);
      const waist = toCm(measurements.waist);
      const hips = toCm(measurements.hips);
      const height = toCm(measurements.height);
      const shoulder = toCm(measurements.shoulder);
      const torso = toCm(measurements.torso);
      const inseam = toCm(measurements.inseam);
      if (bust) mPayload.bust_cm = bust;
      if (waist) mPayload.waist_cm = waist;
      if (hips) mPayload.hips_cm = hips;
      if (height) mPayload.height_cm = height;
      if (shoulder) mPayload.shoulder_width_cm = shoulder;
      if (torso) mPayload.torso_length_cm = torso;
      if (inseam) mPayload.inseam_cm = inseam;
      formData.append("measurements", JSON.stringify(mPayload));

      const res = await fetch(`${import.meta.env.VITE_API_URL}/analyze-studio`, {
        method: "POST",
        body: formData,
      });
      const json = await res.json();
      if (!res.ok) {
        throw new Error(json.detail || "Unable to analyze this photo.");
      }

      onAnalyzeComplete({
        studioData: json,
        photos: {
          frontPreview,
          sidePreview,
          bodyPreview,
        },
        preferences: prefs,
        measurements: mPayload,
        measurementUnit: unit,
        rawMeasurements: measurements,
      });
    } catch (err) {
      setError(
        err.message ||
          "Could not connect to FastAPI on port 8000. Verify the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="vs-container vs-upload-view">
      <div className="vs-upload-head">
        <span className="vs-eyebrow">ANALYSIS SETUP</span>
        <h2>Upload your studio photos.</h2>
        <p>
          Only the front-facing portrait is required for facial geometry and
          photo-based color analysis. Side profile and full-body photos are optional
          visual references you can compare inside your studio dashboard.
        </p>
      </div>

      <div className="vs-note-banner">
        <strong>Best photo quality tips:</strong> Stand facing a window in indirect
        natural daylight · Bare face & zero beauty filters · Camera at eye level ·
        Neutral wall & top · Hair gently back · One person in frame.
      </div>

      <div className="vs-photo-slots">
        <PhotoSlotCard
          id="studioFrontUpload"
          title="1. Front-facing face photo"
          tag="Required"
          isPrimary
          hint="Powers geometry, symmetry, canthal tilt & CIE LAB color analysis."
          preview={frontPreview}
          onSelect={(e) =>
            validateAndPick(e.target.files?.[0], setFrontPhoto, setFrontPreview, e)
          }
          onRemove={() => {
            setFrontPhoto(null);
            setFrontPreview("");
          }}
        />
        <PhotoSlotCard
          id="studioSideUpload"
          title="2. Side / profile photo"
          tag="Optional"
          hint="Visual reference alongside your front-facing dashboard."
          preview={sidePreview}
          onSelect={(e) =>
            validateAndPick(e.target.files?.[0], setSidePhoto, setSidePreview, e)
          }
          onRemove={() => {
            setSidePhoto(null);
            setSidePreview("");
          }}
        />
        <PhotoSlotCard
          id="studioBodyUpload"
          title="3. Full-body photo"
          tag="Optional"
          hint="Visual companion to your optional body measurements."
          preview={bodyPreview}
          onSelect={(e) =>
            validateAndPick(e.target.files?.[0], setBodyPhoto, setBodyPreview, e)
          }
          onRemove={() => {
            setBodyPhoto(null);
            setBodyPreview("");
          }}
        />
      </div>

      {/* Optional drawers */}
      <div className="vs-drawer">
        <button
          type="button"
          className="vs-drawer-btn"
          onClick={() => setOpenDrawer(openDrawer === "prefs" ? "" : "prefs")}
        >
          <span>
            Style & Hair Preferences (Optional)
            <small>
              {prefs.aesthetic} · {prefs.occasion} · {prefs.budget}
            </small>
          </span>
          <span>{openDrawer === "prefs" ? "−" : "+"}</span>
        </button>
        {openDrawer === "prefs" && (
          <div className="vs-drawer-body">
            <div className="vs-input-grid">
              <div className="vs-field">
                <label htmlFor="st-aes">Aesthetic</label>
                <select
                  id="st-aes"
                  value={prefs.aesthetic}
                  onChange={(e) => setPrefs((p) => ({ ...p, aesthetic: e.target.value }))}
                >
                  {[
                    "Help me discover",
                    "Elegant / Old Money",
                    "Soft / Romantic",
                    "Minimalist",
                    "Edgy / Streetwear",
                    "Coquette",
                    "Sporty",
                  ].map((o) => (
                    <option key={o}>{o}</option>
                  ))}
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="st-occ">Main Occasion</label>
                <select
                  id="st-occ"
                  value={prefs.occasion}
                  onChange={(e) => setPrefs((p) => ({ ...p, occasion: e.target.value }))}
                >
                  {[
                    "Everyday wear",
                    "College / Work",
                    "Parties and events",
                    "Date nights",
                    "Traditional / Ethnic wear",
                    "All occasions",
                  ].map((o) => (
                    <option key={o}>{o}</option>
                  ))}
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="st-bud">Budget</label>
                <select
                  id="st-bud"
                  value={prefs.budget}
                  onChange={(e) => setPrefs((p) => ({ ...p, budget: e.target.value }))}
                >
                  {["Affordable", "Mid-range", "Premium"].map((o) => (
                    <option key={o}>{o}</option>
                  ))}
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="st-tex">Natural Hair Texture</label>
                <select
                  id="st-tex"
                  value={prefs.hair_texture}
                  onChange={(e) => setPrefs((p) => ({ ...p, hair_texture: e.target.value }))}
                >
                  <option value="">Not specified</option>
                  <option value="Straight">Straight</option>
                  <option value="Wavy">Wavy</option>
                  <option value="Curly">Curly</option>
                  <option value="Coily">Coily</option>
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="st-mk">Makeup Style</label>
                <select
                  id="st-mk"
                  value={prefs.makeup}
                  onChange={(e) => setPrefs((p) => ({ ...p, makeup: e.target.value }))}
                >
                  {["Natural", "Soft glam", "Full glam", "Minimal / no makeup"].map((o) => (
                    <option key={o}>{o}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="vs-drawer">
        <button
          type="button"
          className="vs-drawer-btn"
          onClick={() => setOpenDrawer(openDrawer === "body" ? "" : "body")}
        >
          <span>
            Body Measurements (Optional)
            <small>Unlocks body-shape silhouette styling and fuller celebrity reference matching</small>
          </span>
          <span>{openDrawer === "body" ? "−" : "+"}</span>
        </button>
        {openDrawer === "body" && (
          <div className="vs-drawer-body">
            <div className="vs-input-grid">
              <div className="vs-field">
                <label htmlFor="bm-unit">Unit</label>
                <select id="bm-unit" value={unit} onChange={(e) => setUnit(e.target.value)}>
                  <option value="cm">Centimetres (cm)</option>
                  <option value="in">Inches (in)</option>
                </select>
              </div>
              {[
                ["bust", "Bust"],
                ["waist", "Waist"],
                ["hips", "Hips"],
                ["height", "Height"],
                ["shoulder", "Shoulder width"],
                ["inseam", "Inseam"],
                ["torso", "Torso length"],
              ].map(([k, lbl]) => (
                <div className="vs-field" key={k}>
                  <label htmlFor={`bm-${k}`}>{lbl} ({unit})</label>
                  <input
                    id={`bm-${k}`}
                    type="number"
                    min="1"
                    step="any"
                    placeholder={`Enter ${unit}`}
                    value={measurements[k]}
                    onChange={(e) =>
                      setMeasurements((m) => ({ ...m, [k]: e.target.value }))
                    }
                  />
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="vs-drawer">
        <button
          type="button"
          className="vs-drawer-btn"
          onClick={() => setOpenDrawer(openDrawer === "color" ? "" : "color")}
        >
          <span>
            Lighting & Optional Color Cues
            <small>
              Photo sampling always runs first — these cues only refine camera white-balance shifts
            </small>
          </span>
          <span>{openDrawer === "color" ? "−" : "+"}</span>
        </button>
        {openDrawer === "color" && (
          <div className="vs-drawer-body">
            <div className="vs-input-grid">
              <div className="vs-field">
                <label htmlFor="cq-light">Photo Lighting</label>
                <select
                  id="cq-light"
                  value={questionnaire.photo_lighting}
                  onChange={(e) =>
                    setQuestionnaire((q) => ({ ...q, photo_lighting: e.target.value }))
                  }
                >
                  <option value="natural_daylight">Natural daylight</option>
                  <option value="warm_indoor">Warm indoor / yellow bulb</option>
                  <option value="cool_fluorescent">Cool indoor / fluorescent</option>
                  <option value="filter_or_makeup">Filter / strong grading</option>
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="cq-mk">Wearing Makeup?</label>
                <select
                  id="cq-mk"
                  value={questionnaire.wearing_makeup}
                  onChange={(e) =>
                    setQuestionnaire((q) => ({ ...q, wearing_makeup: e.target.value }))
                  }
                >
                  <option value="no">No makeup / bare face</option>
                  <option value="light">Very light makeup</option>
                  <option value="yes">Foundation, blush, or lip color</option>
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="cq-vein">Wrist Veins</label>
                <select
                  id="cq-vein"
                  value={questionnaire.vein_color}
                  onChange={(e) =>
                    setQuestionnaire((q) => ({ ...q, vein_color: e.target.value }))
                  }
                >
                  <option value="unsure">Unsure (use photo only)</option>
                  <option value="green">Green / warm teal</option>
                  <option value="blue_purple">Blue / purple</option>
                  <option value="both">Mix of blue & green</option>
                  <option value="olive_greenish">Greenish-olive</option>
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="cq-jewel">Jewelry Preference</label>
                <select
                  id="cq-jewel"
                  value={questionnaire.jewelry_pref}
                  onChange={(e) =>
                    setQuestionnaire((q) => ({ ...q, jewelry_pref: e.target.value }))
                  }
                >
                  <option value="unsure">Unsure (use photo only)</option>
                  <option value="gold">Yellow gold / brass</option>
                  <option value="silver">Silver / white gold</option>
                  <option value="rose_gold">Rose gold</option>
                  <option value="both">Both equally</option>
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="cq-hair">Natural Hair Color</label>
                <select
                  id="cq-hair"
                  value={questionnaire.natural_hair}
                  onChange={(e) =>
                    setQuestionnaire((q) => ({ ...q, natural_hair: e.target.value }))
                  }
                >
                  <option value="unsure">Unsure (use photo only)</option>
                  <option value="platinum_light_blonde">Light blonde</option>
                  <option value="medium_blonde_light_brown">Medium blonde / light brown</option>
                  <option value="medium_brown">Medium brown</option>
                  <option value="dark_brown">Dark brown</option>
                  <option value="black">Natural black</option>
                  <option value="auburn_red">Auburn / copper</option>
                  <option value="grey_silver">Grey / silver</option>
                </select>
              </div>
              <div className="vs-field">
                <label htmlFor="cq-clarity">Preferred Clarity</label>
                <select
                  id="cq-clarity"
                  value={questionnaire.clarity_pref}
                  onChange={(e) =>
                    setQuestionnaire((q) => ({ ...q, clarity_pref: e.target.value }))
                  }
                >
                  <option value="unsure">Unsure (use photo only)</option>
                  <option value="soft_muted">Soft / muted tones</option>
                  <option value="balanced">Balanced</option>
                  <option value="bright_clear">Bright / clear tones</option>
                </select>
              </div>
            </div>
          </div>
        )}
      </div>

      {error && (
        <div className="vs-error-banner" role="alert">
          {error}
        </div>
      )}

      <div className="vs-upload-cta-bar">
        <p>
          <strong>Privacy guarantee:</strong> Your photos are processed strictly in
          memory on your local FastAPI server to extract landmarks and pixel colors —
          nothing is stored on disk or uploaded to external services.
        </p>
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
          <button type="button" className="vs-btn-ghost" onClick={onBack}>
            ← Back
          </button>
          <button
            type="button"
            className="vs-btn-primary"
            onClick={runStudioAnalysis}
            disabled={!frontPhoto || loading}
          >
            {loading ? "Analyzing landmarks & colors..." : "Analyze My Studio Profile →"}
          </button>
        </div>
      </div>
    </div>
  );
}
