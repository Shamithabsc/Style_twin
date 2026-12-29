import { useState } from "react";
import StudioLanding from "./StudioLanding";
import StudioUploadStep from "./StudioUploadStep";
import StudioDashboard from "./StudioDashboard";
import { CelebrityDirectoryPanel } from "./CelebrityMatchCards";
import ColorResultsView, { SavedPalettePanel } from "./ColorResultsView";
import {
  deleteSavedColorProfile,
  getSavedColorProfiles,
  saveColorProfile,
} from "./colorStorage";
import "./studio.css";
import "./color-analysis.css";
import "./celebrity-matches.css";

export default function App() {
  // Views: "landing" | "upload" | "dashboard" | "directory" | "saved" | "saved_detail"
  const [view, setView] = useState("landing");
  const [studioData, setStudioData] = useState(null);
  const [photos, setPhotos] = useState({
    frontPreview: "",
    sidePreview: "",
    bodyPreview: "",
  });
  const [preferences, setPreferences] = useState({});
  const [measurements, setMeasurements] = useState({});
  const [savedPalettes, setSavedPalettes] = useState(() =>
    getSavedColorProfiles()
  );
  const [isColorSaved, setIsColorSaved] = useState(false);
  const [openedSavedEntry, setOpenedSavedEntry] = useState(null);
  const [matchesLoading, setMatchesLoading] = useState(false);
  const [matchesError, setMatchesError] = useState("");

  function handleAnalyzeComplete({
    studioData: nextData,
    photos: nextPhotos,
    preferences: nextPrefs,
    measurements: nextMeas,
  }) {
    setStudioData(nextData);
    setPhotos(nextPhotos);
    setPreferences(nextPrefs);
    setMeasurements(nextMeas);
    setIsColorSaved(false);
    setMatchesError("");
    setView("dashboard");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleRematchCelebrities(customWeights) {
    if (!studioData) return;
    setMatchesLoading(true);
    setMatchesError("");
    try {
      const cFeatures = studioData.color_analysis?.extracted_features || {};
      const payload = {
        ...measurements,
        body_shape: studioData.body_profile?.body_shape || undefined,
        face_shape: studioData.geometry?.face_shape?.primary_shape || undefined,
        seasonal_color_type: cFeatures.subseason || undefined,
        season_family: cFeatures.seasonal_family || undefined,
        skin_undertone: cFeatures.undertone || undefined,
        skin_depth: cFeatures.depth || undefined,
        contrast_level: cFeatures.contrast || undefined,
        chroma: cFeatures.chroma || undefined,
        hair_texture: preferences.hair_texture || undefined,
        weights: customWeights,
        top_n: 6,
      };

      const res = await fetch(`${import.meta.env.VITE_API_URL}/celebrity-matches`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const json = await res.json();
      if (!res.ok) {
        throw new Error(json.detail || "Unable to recalculate celebrity matches.");
      }
      setStudioData((prev) =>
        prev ? { ...prev, celebrity_matches: json } : prev
      );
    } catch (err) {
      setMatchesError(
        err.message || "Could not connect to FastAPI on port 8000."
      );
    } finally {
      setMatchesLoading(false);
    }
  }

  function handleSaveColor(colorResult) {
    if (!colorResult) return;
    const updated = saveColorProfile(colorResult);
    setSavedPalettes(updated);
    setIsColorSaved(true);
  }

  function handleDeleteSaved(savedId) {
    setSavedPalettes(deleteSavedColorProfile(savedId));
  }

  return (
    <div className="vs-shell">
      <header className="vs-nav">
        <div className="vs-nav-inner">
          <button
            type="button"
            className="vs-brand"
            onClick={() => {
              setView("landing");
              window.scrollTo({ top: 0, behavior: "smooth" });
            }}
          >
            <span className="vs-brand-mark">✳</span>
            <span>
              Your Style Twin <small>Veyra</small>
            </span>
          </button>

          <nav className="vs-nav-links" aria-label="Primary studio navigation">
            <button
              type="button"
              className={`vs-pill-btn ${view === "upload" ? "active" : ""}`}
              onClick={() => {
                setView("upload");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              {studioData ? "New Analysis" : "Start Analysis"}
            </button>

            {studioData && (
              <button
                type="button"
                className={`vs-pill-btn ${view === "dashboard" ? "active" : ""}`}
                onClick={() => {
                  setView("dashboard");
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }}
              >
                My Studio Results
              </button>
            )}

            <button
              type="button"
              className={`vs-pill-btn ${view === "directory" ? "active" : ""}`}
              onClick={() => {
                setView("directory");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              Demo Profiles
            </button>

            <button
              type="button"
              className={`vs-pill-btn ${
                view === "saved" || view === "saved_detail" ? "active" : ""
              }`}
              onClick={() => {
                setSavedPalettes(getSavedColorProfiles());
                setView("saved");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              Saved Palettes{savedPalettes.length > 0 ? ` (${savedPalettes.length})` : ""}
            </button>
          </nav>
        </div>
      </header>

      <main>
        {view === "landing" && (
          <StudioLanding
            onStartAnalysis={() => {
              setView("upload");
              window.scrollTo({ top: 0, behavior: "smooth" });
            }}
            onOpenDirectory={() => {
              setView("directory");
              window.scrollTo({ top: 0, behavior: "smooth" });
            }}
            onOpenSavedPalettes={() => {
              setSavedPalettes(getSavedColorProfiles());
              setView("saved");
              window.scrollTo({ top: 0, behavior: "smooth" });
            }}
            savedCount={savedPalettes.length}
          />
        )}

        {view === "upload" && (
          <StudioUploadStep
            initialPreferences={preferences}
            onAnalyzeComplete={handleAnalyzeComplete}
            onBack={() =>
              setView(studioData ? "dashboard" : "landing")
            }
          />
        )}

        {view === "dashboard" && studioData && (
          <StudioDashboard
            studioData={studioData}
            photos={photos}
            preferences={preferences}
            isColorSaved={isColorSaved}
            onSaveColor={handleSaveColor}
            onRematchCelebrities={handleRematchCelebrities}
            matchesLoading={matchesLoading}
            matchesError={matchesError}
            onNewUpload={() => {
              setView("upload");
              window.scrollTo({ top: 0, behavior: "smooth" });
            }}
          />
        )}

        {view === "directory" && (
          <div className="vs-container" style={{ paddingTop: 28 }}>
            <CelebrityDirectoryPanel
              onBack={() => setView(studioData ? "dashboard" : "landing")}
            />
          </div>
        )}

        {view === "saved" && (
          <div className="vs-container" style={{ paddingTop: 28 }}>
            <section className="st-panel st-panel-wide">
              <SavedPalettePanel
                savedProfiles={savedPalettes}
                onOpenProfile={(entry) => {
                  setOpenedSavedEntry(entry);
                  setView("saved_detail");
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }}
                onDeleteProfile={handleDeleteSaved}
                onStartNewAnalysis={() => setView("upload")}
              />
              <button
                type="button"
                className="vs-btn-ghost"
                style={{ marginTop: 18 }}
                onClick={() => setView(studioData ? "dashboard" : "landing")}
              >
                ← Back
              </button>
            </section>
          </div>
        )}

        {view === "saved_detail" && openedSavedEntry?.result && (
          <div className="vs-container" style={{ paddingTop: 28 }}>
            <section className="st-panel st-panel-wide">
              <ColorResultsView
                colorResult={openedSavedEntry.result}
                isSaved
                onAnalyzeAgain={() => setView("upload")}
              />
              <button
                type="button"
                className="vs-btn-ghost"
                style={{ marginTop: 18 }}
                onClick={() => setView("saved")}
              >
                ← Back to Saved Palettes
              </button>
            </section>
          </div>
        )}
      </main>

      <footer className="vs-footer">
        <div className="vs-container vs-footer-inner">
          <span>Your Style Twin · Veyra — Personal Styling & Geometry Studio</span>
          <span>
            Photos processed in memory only · Geometry & color outputs are rule-based estimates
          </span>
        </div>
      </footer>
    </div>
  );
}
