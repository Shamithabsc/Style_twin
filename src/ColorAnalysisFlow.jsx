import { useEffect, useState } from "react";
import ColorResultsView from "./ColorResultsView";
import "./color-analysis.css";

const DEFAULT_QUESTIONNAIRE = {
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

const PHOTO_PREP_TIPS = [
  {
    icon: "☀",
    title: "Indirect natural daylight",
    text: "Stand facing a window with soft daylight (avoid direct noon sun or yellow bedroom bulbs).",
  },
  {
    icon: "◌",
    title: "Bare face, zero filters",
    text: "Remove tinted moisturizer, lipstick, heavy blush, and phone beauty filters if possible.",
  },
  {
    icon: "◇",
    title: "Neutral top & background",
    text: "Avoid bright neon shirts or strongly colored walls—they bounce color cast onto your cheeks.",
  },
  {
    icon: "↑",
    title: "Hair back & face forward",
    text: "Pull hair back gently if dyed, look straight at the camera, and keep glasses off if possible.",
  },
];

export default function ColorAnalysisFlow({
  existingPhoto = null,
  existingPreview = "",
  colorResult = null,
  onColorResultChange,
  onSavePalette,
  isCurrentSaved = false,
  onBack,
  backLabel = "← Back",
  onOpenFullDashboard = null,
}) {
  const [subStep, setSubStep] = useState(colorResult ? "results" : "prep");
  const [questionnaire, setQuestionnaire] = useState(DEFAULT_QUESTIONNAIRE);
  const [localPhoto, setLocalPhoto] = useState(existingPhoto);
  const [localPreview, setLocalPreview] = useState(existingPreview);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Sync existing photo only when user hasn't picked a dedicated photo yet
  useEffect(() => {
    if (!localPhoto && existingPhoto) {
      setLocalPhoto(existingPhoto);
      setLocalPreview(existingPreview);
    }
  }, [existingPhoto, existingPreview, localPhoto]);

  useEffect(() => {
    if (colorResult && subStep !== "quiz" && subStep !== "upload") {
      setSubStep("results");
    }
  }, [colorResult]);

  function updateAnswer(field, value) {
    setQuestionnaire((prev) => ({ ...prev, [field]: value }));
  }

  function handlePhotoChange(event) {
    const file = event.target.files?.[0];
    setError("");

    if (!file) return;

    const allowed = ["image/jpeg", "image/png", "image/webp"];
    if (!allowed.includes(file.type)) {
      setError("Please upload a JPG, PNG, or WEBP image.");
      event.target.value = "";
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("Image must be smaller than 10 MB.");
      event.target.value = "";
      return;
    }

    setLocalPhoto(file);
    setLocalPreview(URL.createObjectURL(file));
  }

  function useExistingPhoto() {
    if (existingPhoto) {
      setLocalPhoto(existingPhoto);
      setLocalPreview(existingPreview);
      setError("");
    }
  }

  async function runColorAnalysis() {
    if (!localPhoto) {
      setError("Please upload a clear front-facing photo first.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("photo", localPhoto);
      formData.append("questionnaire", JSON.stringify(questionnaire));

      const response = await fetch(`${import.meta.env.VITE_API_URL}/analyze-color`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to complete personal color analysis."
        );
      }

      onColorResultChange(data);
      setSubStep("results");
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      setError(
        err.message ||
          "Could not connect to the backend. Check that FastAPI is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  }

  const answeredCount = Object.entries(questionnaire).filter(
    ([key, val]) =>
      key !== "photo_lighting" && key !== "wearing_makeup" && val !== "unsure"
  ).length;

  return (
    <section className="st-panel st-panel-wide">
      <div className="st-panel-heading">
        <span className="st-section-number">PERSONAL COLOR ANALYSIS</span>
        <h2>Discover your 12-season color palette.</h2>
        <p>
          A transparent, rule-based seasonal analysis combining MediaPipe facial
          region sampling with your optional guided questionnaire.
        </p>
      </div>

      {/* Step-by-step sub-navigation */}
      <div className="ca-substeps" role="tablist" aria-label="Color analysis steps">
        <button
          type="button"
          className={`ca-substep-chip ${
            subStep === "prep" ? "active" : "done"
          }`}
          onClick={() => setSubStep("prep")}
        >
          <span>1</span> Photo Prep
        </button>
        <button
          type="button"
          className={`ca-substep-chip ${
            subStep === "quiz" ? "active" : answeredCount > 0 ? "done" : ""
          }`}
          onClick={() => setSubStep("quiz")}
        >
          <span>2</span> Questionnaire ({answeredCount}/9)
        </button>
        <button
          type="button"
          className={`ca-substep-chip ${
            subStep === "upload" ? "active" : localPhoto ? "done" : ""
          }`}
          onClick={() => setSubStep("upload")}
        >
          <span>3</span> Upload & Analyze
        </button>
        {colorResult && (
          <button
            type="button"
            className={`ca-substep-chip ${
              subStep === "results" ? "active" : "done"
            }`}
            onClick={() => setSubStep("results")}
          >
            <span>4</span> Results & Palette
          </button>
        )}
      </div>

      {/* Sub-step 1: Photo preparation instructions */}
      {subStep === "prep" && (
        <div>
          <div className="ca-disclaimer-banner">
            <span className="ca-disclaimer-icon">i</span>
            <div>
              <strong>Transparent methodology</strong>
              This module does <em>not</em> claim to use a trained AI model. It
              uses MediaPipe FaceMesh landmarks, OpenCV CIE LAB color sampling,
              and a transparent 12-season rule-based scoring formula. Lighting,
              filters, and makeup affect photo estimates.
            </div>
          </div>

          <div className="ca-prep-grid">
            {PHOTO_PREP_TIPS.map((tip) => (
              <article className="ca-prep-card" key={tip.title}>
                <span className="ca-prep-badge">{tip.icon}</span>
                <div>
                  <h4>{tip.title}</h4>
                  <p>{tip.text}</p>
                </div>
              </article>
            ))}
          </div>

          <div className="ca-avoid-strip">
            <strong>For the most reliable estimate:</strong> Skip ring-light
            glare, sunset golden-hour lighting, heavy bronzer, colored contact
            lenses, and portrait-mode filters. You can still upload any clear
            photo—our lighting check will flag any strong cast or exposure
            issues.
          </div>

          <div className="ca-action-row">
            <button
              type="button"
              className="st-primary-button"
              onClick={() => setSubStep("quiz")}
            >
              Continue to guided questionnaire <span>→</span>
            </button>
            <button
              type="button"
              className="st-secondary-button"
              onClick={() => setSubStep("upload")}
            >
              Skip questionnaire & upload photo
            </button>
          </div>
        </div>
      )}

      {/* Sub-step 2: Guided questionnaire */}
      {subStep === "quiz" && (
        <div>
          <p
            style={{
              fontSize: 12.5,
              color: "#766868",
              lineHeight: 1.65,
              marginTop: 0,
              marginBottom: 18,
            }}
          >
            Answer as many questions as you feel confident about. These cues
            help balance out camera white-balance shifts and improve undertone,
            depth, chroma, and contrast estimates. Leave anything unsure as{" "}
            <strong>Unsure / skip</strong>.
          </p>

          <div className="ca-quiz-grid">
            <div className="ca-quiz-card">
              <label htmlFor="ca-vein">Inner wrist veins in daylight</label>
              <p className="ca-quiz-hint">
                Look at the inside of your wrist near a window.
              </p>
              <select
                id="ca-vein"
                value={questionnaire.vein_color}
                onChange={(e) => updateAnswer("vein_color", e.target.value)}
              >
                <option value="unsure">Unsure / skip</option>
                <option value="green">Mostly green or warm teal</option>
                <option value="blue_purple">Mostly blue or purple</option>
                <option value="both">Mix of blue & green (neutral)</option>
                <option value="olive_greenish">
                  Greenish-olive / hard to tell
                </option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-jewelry">Most flattering jewelry metal</label>
              <p className="ca-quiz-hint">
                Which metal makes your skin look brighter and smoother?
              </p>
              <select
                id="ca-jewelry"
                value={questionnaire.jewelry_pref}
                onChange={(e) => updateAnswer("jewelry_pref", e.target.value)}
              >
                <option value="unsure">Unsure / skip</option>
                <option value="gold">Yellow gold / brass</option>
                <option value="silver">Silver / white gold / platinum</option>
                <option value="rose_gold">Rose gold / champagne gold</option>
                <option value="both">Both gold and silver equally</option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-sun">How your skin reacts to sun</label>
              <p className="ca-quiz-hint">
                A gentle supporting cue (not a strict undertone rule).
              </p>
              <select
                id="ca-sun"
                value={questionnaire.sun_reaction}
                onChange={(e) => updateAnswer("sun_reaction", e.target.value)}
              >
                <option value="unsure">Unsure / skip</option>
                <option value="tan_easily">Tans easily, rarely burns</option>
                <option value="burn_then_tan">Burns slightly, then tans</option>
                <option value="burn_easily">Burns easily, rarely tans</option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-hair">Natural hair color (at the roots)</label>
              <p className="ca-quiz-hint">
                Helps estimate overall depth and hair-to-skin contrast reliably.
              </p>
              <select
                id="ca-hair"
                value={questionnaire.natural_hair}
                onChange={(e) => updateAnswer("natural_hair", e.target.value)}
              >
                <option value="unsure">Unsure / skip</option>
                <option value="platinum_light_blonde">
                  Platinum / light blonde
                </option>
                <option value="medium_blonde_light_brown">
                  Medium blonde / light brown
                </option>
                <option value="medium_brown">Medium brown</option>
                <option value="dark_brown">Dark brown</option>
                <option value="black">Natural black</option>
                <option value="auburn_red">Auburn / warm red / copper</option>
                <option value="grey_silver">Grey / silver / white</option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-eyes">Natural eye color</label>
              <p className="ca-quiz-hint">
                Improves depth estimation even if photo lighting hides iris
                detail.
              </p>
              <select
                id="ca-eyes"
                value={questionnaire.eye_color}
                onChange={(e) => updateAnswer("eye_color", e.target.value)}
              >
                <option value="unsure">Unsure / skip</option>
                <option value="light_blue_grey_green">
                  Light blue, grey, or green
                </option>
                <option value="hazel_amber_light_brown">
                  Hazel, amber, or light brown
                </option>
                <option value="medium_brown">Medium brown</option>
                <option value="dark_brown_black">Dark brown or black-brown</option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-clothes-temp">
                Clothing colors that earn compliments
              </label>
              <p className="ca-quiz-hint">
                Think about tops worn directly beneath your chin.
              </p>
              <select
                id="ca-clothes-temp"
                value={questionnaire.best_clothing_temp}
                onChange={(e) =>
                  updateAnswer("best_clothing_temp", e.target.value)
                }
              >
                <option value="unsure">Unsure / skip</option>
                <option value="warm_earth">
                  Terracotta, olive, peach, camel, cream
                </option>
                <option value="cool_berry_blue">
                  Berry, cool blue, lavender, grey, optic white
                </option>
                <option value="neutral_both">
                  Both warm and cool shades work similarly
                </option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-clarity">Soft/muted vs. bright/clear</label>
              <p className="ca-quiz-hint">
                Do dusty shades harmonize better than vivid saturated shades?
              </p>
              <select
                id="ca-clarity"
                value={questionnaire.clarity_pref}
                onChange={(e) => updateAnswer("clarity_pref", e.target.value)}
              >
                <option value="unsure">Unsure / skip</option>
                <option value="soft_muted">
                  Soft, dusty, muted colors (sage, mauve, taupe)
                </option>
                <option value="balanced">Balanced middle-ground shades</option>
                <option value="bright_clear">
                  Bright, crisp, clear colors (cobalt, coral, emerald)
                </option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-depth">Light vs. medium vs. deep tones</label>
              <p className="ca-quiz-hint">
                Which depth feels most flattering near your face?
              </p>
              <select
                id="ca-depth"
                value={questionnaire.preferred_depth}
                onChange={(e) =>
                  updateAnswer("preferred_depth", e.target.value)
                }
              >
                <option value="unsure">Unsure / skip</option>
                <option value="light_pastel">
                  Light & airy pastels / soft ivory
                </option>
                <option value="medium_rich">
                  Medium rich colors / warm taupe or teal
                </option>
                <option value="deep_dark">
                  Deep dark shades (burgundy, forest, navy, black)
                </option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-olive">Do foundations often look too orange/pink?</label>
              <p className="ca-quiz-hint">
                A classic real-world hint for Olive/Neutral undertones.
              </p>
              <select
                id="ca-olive"
                value={questionnaire.undertone_guess}
                onChange={(e) =>
                  updateAnswer("undertone_guess", e.target.value)
                }
              >
                <option value="unsure">Unsure / skip</option>
                <option value="olive">
                  Yes—many look too pink or orange (possible olive)
                </option>
                <option value="not_olive">No, standard matches work fine</option>
              </select>
            </div>

            <div className="ca-quiz-card">
              <label htmlFor="ca-photo-light">
                Your photo lighting & makeup check
              </label>
              <p className="ca-quiz-hint">
                Lets our scorer adjust trust between your photo and answers.
              </p>
              <select
                id="ca-photo-light"
                value={questionnaire.photo_lighting}
                onChange={(e) => updateAnswer("photo_lighting", e.target.value)}
                style={{ marginBottom: 8 }}
              >
                <option value="natural_daylight">Natural daylight</option>
                <option value="warm_indoor">Warm indoor / yellow bulb</option>
                <option value="cool_fluorescent">
                  Cool indoor / fluorescent light
                </option>
                <option value="filter_or_makeup">
                  Has filter / strong color grading
                </option>
              </select>
              <select
                id="ca-makeup-check"
                aria-label="Wearing makeup in photo"
                value={questionnaire.wearing_makeup}
                onChange={(e) => updateAnswer("wearing_makeup", e.target.value)}
              >
                <option value="no">No makeup / bare face</option>
                <option value="light">Very light / minimal makeup</option>
                <option value="yes">Wearing foundation, blush, or lipstick</option>
              </select>
            </div>
          </div>

          <div className="ca-action-row">
            <button
              type="button"
              className="st-secondary-button"
              onClick={() => setSubStep("prep")}
            >
              ← Back to photo prep
            </button>
            <button
              type="button"
              className="st-primary-button"
              onClick={() => setSubStep("upload")}
            >
              Continue to photo upload <span>→</span>
            </button>
          </div>
        </div>
      )}

      {/* Sub-step 3: Photo upload & run analysis */}
      {subStep === "upload" && (
        <div>
          {existingPhoto && localPhoto !== existingPhoto && (
            <div className="ca-reuse-banner">
              <div>
                <strong>You already uploaded a face photo</strong>
                Reuse it here or upload a fresh bare-face daylight photo for
                better color accuracy.
              </div>
              <button
                type="button"
                className="ca-reuse-btn"
                onClick={useExistingPhoto}
              >
                Use my face photo
              </button>
            </div>
          )}

          <label className="st-upload-area" htmlFor="colorPhotoUpload">
            {localPreview ? (
              <img
                className="st-photo-preview"
                src={localPreview}
                alt="Selected portrait for personal color analysis"
              />
            ) : (
              <>
                <span className="st-upload-icon">↑</span>
                <strong>Upload a clear front-facing photo</strong>
                <span>JPG, PNG or WEBP · Maximum 10 MB · Natural light best</span>
              </>
            )}

            <input
              id="colorPhotoUpload"
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={handlePhotoChange}
            />

            {localPreview && (
              <span className="st-change-photo">Choose a different photo</span>
            )}
          </label>

          {error && (
            <div className="st-error" role="alert">
              {error}
            </div>
          )}

          <div className="ca-action-row" style={{ marginTop: 18 }}>
            <button
              type="button"
              className="st-secondary-button"
              onClick={() => setSubStep("quiz")}
            >
              ← Back to questionnaire
            </button>
            <button
              type="button"
              className="st-primary-button"
              onClick={runColorAnalysis}
              disabled={!localPhoto || loading}
            >
              {loading
                ? "Analyzing facial color regions..."
                : "Analyze my personal colors"}
              {!loading && <span>→</span>}
            </button>
          </div>
        </div>
      )}

      {/* Sub-step 4: Full Results */}
      {subStep === "results" && colorResult && (
        <ColorResultsView
          colorResult={colorResult}
          previewUrl={localPreview}
          isSaved={isCurrentSaved}
          onSavePalette={() => onSavePalette && onSavePalette(colorResult)}
          onAnalyzeAgain={() => setSubStep("upload")}
          onSelectQuestionnaireEdit={() => setSubStep("quiz")}
          onOpenFullDashboard={onOpenFullDashboard}
        />
      )}

      {onBack && (
        <button
          type="button"
          className="st-secondary-button"
          onClick={onBack}
          style={{ marginTop: 22 }}
        >
          {backLabel}
        </button>
      )}
    </section>
  );
}
