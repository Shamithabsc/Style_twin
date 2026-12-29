import { getPersonalizedOutfits } from "./outfitRecommendations";
import "./outfit-recommendations.css";

export default function OutfitRecommendations({
  preferences,
  bodyResult,
  colorProfile = null,
}) {
  const outfits = getPersonalizedOutfits({
    preferences,
    bodyResult,
    colorProfile,
  });

  return (
    <section className="outfit-section">
      <div className="outfit-heading">
        <p className="outfit-eyebrow">YOUR PERSONAL STYLE GUIDE</p>
        <h2>Outfits picked for you</h2>
        <p>
          Explore outfit ideas based on your preferences,
          occasion, and budget.
        </p>
      </div>

      <div className="outfit-context">
        <span>Occasion: {preferences?.occasion || "Everyday wear"}</span>
        <span>Budget: {preferences?.budget || "Affordable"}</span>
        <span>Style: {preferences?.aesthetic || "Versatile"}</span>
      </div>

      <div className="outfit-grid">
        {outfits.map((outfit) => (
          <article className="outfit-card" key={outfit.id}>
            <p className="outfit-number">LOOK {outfit.id}</p>
            <h3>{outfit.name}</h3>

            <div className="outfit-details">
              <p><strong>Top</strong>{outfit.top}</p>
              <p><strong>Bottom</strong>{outfit.bottom}</p>
              <p><strong>Layer</strong>{outfit.layer}</p>
              <p><strong>Footwear</strong>{outfit.shoes}</p>
              <p><strong>Accessories</strong>{outfit.accessories}</p>
            </div>

            <div className="outfit-colors">
              <strong>
                {outfit.colorSeasonName
                  ? `Suggested colours (${outfit.colorSeasonName})`
                  : "Suggested colours"}
              </strong>
              <div className="outfit-color-list">
                {outfit.colorSwatches?.length > 0
                  ? outfit.colorSwatches.map((swatch) => (
                      <span
                        className="outfit-color outfit-color-swatch"
                        key={`${outfit.id}-${swatch.hex}`}
                        title={`${swatch.name} (${swatch.hex})`}
                      >
                        <i
                          className="outfit-swatch-dot"
                          style={{ backgroundColor: swatch.hex }}
                          aria-hidden="true"
                        />
                        {swatch.name}
                      </span>
                    ))
                  : outfit.colors.map((color) => (
                      <span className="outfit-color" key={color}>
                        {color}
                      </span>
                    ))}
              </div>
            </div>

            {outfit.colorTip && (
              <div className="outfit-tip">
                <strong>Colour harmony tip</strong>
                <p>{outfit.colorTip}</p>
              </div>
            )}

            <div className="outfit-tip">
              <strong>Styling tip</strong>
              <p>{outfit.bodyTip}</p>
            </div>

            <div className="outfit-tip">
              <strong>Budget tip</strong>
              <p>{outfit.budgetTip}</p>
            </div>
          </article>
        ))}
      </div>

      <p className="outfit-disclaimer">
        These are outfit ideas, not live shopping results.
        Prices and availability are not verified.
      </p>
    </section>
  );
}

