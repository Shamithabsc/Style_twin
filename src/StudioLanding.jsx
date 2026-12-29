import heroImg from "./assets/studio-hero.jpg";
import hairImg from "./assets/look-hair-editorial.jpg";
import makeupImg from "./assets/look-makeup-editorial.jpg";
import outfitImg from "./assets/look-outfit-editorial.jpg";

export default function StudioLanding({
  onStartAnalysis,
  onOpenDirectory,
  onOpenSavedPalettes,
  savedCount = 0,
}) {
  return (
    <div className="vs-container">
      {/* Hero */}
      <section className="vs-hero">
        <div className="vs-hero-copy">
          <span className="vs-eyebrow">PERSONAL APPEARANCE & STYLING STUDIO</span>
          <h1>
            Discover your geometry,
            <br />
            <em>your colors,</em> and your style.
          </h1>
          <p>
            Upload a single front-facing portrait to explore roll-corrected facial
            geometry, real photo-based 12-season color sampling, symmetry, eye tilt,
            and personalized hair, makeup, and outfit guidance — with every formula
            transparently explained.
          </p>

          <div className="vs-hero-cta">
            <button
              type="button"
              className="vs-btn-primary"
              onClick={onStartAnalysis}
            >
              Start My Analysis <span>→</span>
            </button>
            <button
              type="button"
              className="vs-btn-ghost"
              onClick={onOpenDirectory}
            >
              Explore Demo Profiles
            </button>
            {savedCount > 0 && (
              <button
                type="button"
                className="vs-btn-ghost"
                onClick={onOpenSavedPalettes}
              >
                Saved Palettes ({savedCount})
              </button>
            )}
          </div>

          <div className="vs-hero-trust">
            <span>✓ 478 MediaPipe landmarks</span>
            <span>✓ Real CIE LAB photo color sampling</span>
            <span>✓ Photos analyzed in memory only</span>
          </div>
        </div>

        <div className="vs-hero-visual">
          <div className="vs-hero-frame">
            <img
              src={heroImg}
              alt="Minimalist beauty atelier portrait showing natural daylight lighting for face analysis"
            />
            {/* Delicate editorial hairline overlay demonstrating face analysis */}
            <svg
              className="vs-hero-guide-svg"
              viewBox="0 0 300 400"
              preserveAspectRatio="none"
              aria-hidden="true"
            >
              <line x1="150" y1="68" x2="150" y2="302" stroke="#fff" strokeOpacity="0.65" strokeDasharray="3 5" strokeWidth="1.2" />
              <line x1="88" y1="168" x2="212" y2="168" stroke="#fff" strokeOpacity="0.7" strokeWidth="1" />
              <line x1="100" y1="226" x2="200" y2="226" stroke="#fff" strokeOpacity="0.55" strokeDasharray="2 4" strokeWidth="1" />
              <circle cx="150" cy="168" r="2.6" fill="#fff" />
              <circle cx="118" cy="168" r="2.4" fill="#fff" />
              <circle cx="182" cy="168" r="2.4" fill="#fff" />
              <circle cx="150" cy="212" r="2.4" fill="#fff" />
              <circle cx="150" cy="242" r="2.4" fill="#fff" />
              <circle cx="150" cy="288" r="2.6" fill="#fff" />
              <ellipse cx="150" cy="196" rx="58" ry="88" fill="none" stroke="#fff" strokeOpacity="0.38" strokeWidth="1" />
            </svg>
          </div>

          <div className="vs-float-chip top">
            <small>Face Geometry</small>
            <strong>478 Landmarks · Roll-Corrected</strong>
          </div>

          <div className="vs-float-chip bottom">
            <small>Sampled Palette</small>
            <strong>12-Season Color Harmony</strong>
            <div className="vs-float-swatches" aria-hidden="true">
              <i style={{ backgroundColor: "#7E835C" }} />
              <i style={{ backgroundColor: "#C28067" }} />
              <i style={{ backgroundColor: "#DAA389" }} />
              <i style={{ backgroundColor: "#ECE3D3" }} />
              <i style={{ backgroundColor: "#5E8C88" }} />
            </div>
          </div>
        </div>
      </section>

      {/* Capabilities Preview */}
      <section className="vs-landing-band">
        <div className="vs-band-head">
          <div>
            <span className="vs-eyebrow">INSIDE THE STUDIO</span>
            <h2>Every insight, transparently calculated.</h2>
          </div>
          <p>
            No black-box beauty ratings or random palettes. Every geometry ratio,
            symmetry score, eye angle, and sampled skin swatch includes an expandable
            step-by-step explanation.
          </p>
        </div>

        <div className="vs-feature-grid">
          <article className="vs-feature-tile">
            <span className="vs-feature-num">01</span>
            <h3>Face Geometry & Shape</h3>
            <p>
              Normalized length, forehead, cheekbone, and jaw ratios matched across
              6 classic face-shape templates with runner-up similarity shares.
            </p>
          </article>
          <article className="vs-feature-tile">
            <span className="vs-feature-num">02</span>
            <h3>Symmetry & Mirror</h3>
            <p>
              Midline-mirrored comparison across 6 regions plus a live left/right
              mirror visualization built directly from your uploaded photo.
            </p>
          </article>
          <article className="vs-feature-tile">
            <span className="vs-feature-num">03</span>
            <h3>Eye Tilt & Proportions</h3>
            <p>
              Roll-corrected canthal tilt angles (with a ±2° neutral band) and five
              educational proportion ratios compared against 1.618.
            </p>
          </article>
          <article className="vs-feature-tile">
            <span className="vs-feature-num">04</span>
            <h3>Photo Color Analysis</h3>
            <p>
              Real forehead, cheek, lip, brow, and iris pixel sampling converted to
              CIE LAB to estimate undertone, depth, chroma, contrast, and season.
            </p>
          </article>
        </div>
      </section>

      {/* Editorial Preview Trio */}
      <section className="vs-landing-band">
        <div className="vs-band-head">
          <div>
            <span className="vs-eyebrow">CURATED GUIDANCE</span>
            <h2>Geometry meets everyday styling.</h2>
          </div>
          <button
            type="button"
            className="vs-btn-primary"
            onClick={onStartAnalysis}
          >
            Open Analysis Studio →
          </button>
        </div>

        <div className="vs-editorial-trio">
          <figure className="vs-editorial-figure">
            <div className="vs-editorial-img-wrap">
              <img src={hairImg} alt="Layered wavy hairstyle inspiration in warm sunlit studio" loading="lazy" />
            </div>
            <figcaption>
              <strong>Hairstyle Direction</strong>
              <span>Cuts, partings, and hair color notes matched to your proportions.</span>
            </figcaption>
          </figure>
          <figure className="vs-editorial-figure">
            <div className="vs-editorial-img-wrap">
              <img src={makeupImg} alt="Minimalist makeup flatlay with lipsticks, blush, and metallic jewelry" loading="lazy" />
            </div>
            <figcaption>
              <strong>Makeup & Metals</strong>
              <span>Blush placement, liner tilt tips, lip shades, and jewelry metals.</span>
            </figcaption>
          </figure>
          <figure className="vs-editorial-figure">
            <div className="vs-editorial-img-wrap">
              <img src={outfitImg} alt="Minimalist capsule wardrobe flatlay in warm neutrals and sage" loading="lazy" />
            </div>
            <figcaption>
              <strong>Wardrobe & Silhouettes</strong>
              <span>Necklines, seasonal palettes, and versatile capsule combinations.</span>
            </figcaption>
          </figure>
        </div>
      </section>
    </div>
  );
}
