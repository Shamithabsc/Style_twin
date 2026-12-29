
const DEFAULT_COLORS = ["Navy", "White", "Beige"];

function normalize(value) {
  return String(value ?? "").trim().toLowerCase();
}

function getBodyShape(bodyResult) {
  if (!bodyResult) return "";
  if (typeof bodyResult === "string") return bodyResult;

  return (
    bodyResult.body_shape ||
    bodyResult.bodyShape ||
    bodyResult.shape ||
    bodyResult.predicted_shape ||
    ""
  );
}

function getFitTip(bodyShape) {
  const shape = normalize(bodyShape);

  if (shape.includes("pear") || shape.includes("triangle")) {
    return "Try structured tops or interesting necklines with your preferred bottoms.";
  }

  if (shape.includes("hourglass")) {
    return "Explore wrap-style pieces, fitted clothes, or relaxed cuts based on your preference.";
  }

  if (shape.includes("rectangle")) {
    return "Experiment with layers, textures, and a mix of fitted and relaxed pieces.";
  }

  if (shape.includes("apple") || shape.includes("inverted")) {
    return "Try open necklines, comfortable layers, and different silhouettes.";
  }

  return "Experiment with different fits and layers to discover what feels comfortable to you.";
}

function getOutfitTemplates(occasion) {
  const value = normalize(occasion);

  if (value.includes("formal") || value.includes("office") || value.includes("work")) {
    return [
      {
        name: "Smart & Polished",
        top: "Crisp shirt or elegant blouse",
        bottom: "Tailored trousers",
        layer: "Structured blazer",
        shoes: "Loafers or closed-toe flats",
        accessories: "Simple watch and minimal jewellery",
      },
      {
        name: "Modern Professional",
        top: "Fine-knit top or clean-cut shirt",
        bottom: "Straight-leg trousers or midi skirt",
        layer: "Lightweight jacket",
        shoes: "Low heels or polished flats",
        accessories: "Structured bag and subtle earrings",
      },
      {
        name: "Business Casual",
        top: "Solid-colour top",
        bottom: "Tailored pants or dark jeans",
        layer: "Cardigan or relaxed blazer",
        shoes: "Loafers or clean sneakers",
        accessories: "Belt and everyday bag",
      },
    ];
  }

  if (value.includes("traditional") || value.includes("ethnic") || value.includes("festive")) {
    return [
      {
        name: "Classic Ethnic",
        top: "Kurta in a colour you enjoy",
        bottom: "Straight pants or churidar-style bottoms",
        layer: "Dupatta or light stole",
        shoes: "Juttis or comfortable sandals",
        accessories: "Earrings and a bracelet",
      },
      {
        name: "Contemporary Ethnic",
        top: "Short kurta or ethnic tunic",
        bottom: "Wide-leg pants or long skirt",
        layer: "Coordinating dupatta, if desired",
        shoes: "Flats or block heels",
        accessories: "Small handbag and minimal jewellery",
      },
      {
        name: "Festive Look",
        top: "Embroidered or textured kurta",
        bottom: "Coordinated trousers or skirt",
        layer: "Complementary dupatta or shawl",
        shoes: "Dressy sandals or juttis",
        accessories: "Festive earrings and a clutch",
      },
    ];
  }

  if (value.includes("party") || value.includes("evening") || value.includes("date")) {
    return [
      {
        name: "Elegant Evening",
        top: "Satin-style top or statement blouse",
        bottom: "Tailored trousers or midi skirt",
        layer: "Cropped jacket or light shawl",
        shoes: "Dressy flats, heels, or boots",
        accessories: "Statement earrings and small bag",
      },
      {
        name: "Minimal Chic",
        top: "Monochrome top",
        bottom: "Coordinated skirt or wide-leg trousers",
        layer: "Sleek jacket, if needed",
        shoes: "Minimal heels or dressy flats",
        accessories: "One standout accessory",
      },
      {
        name: "Relaxed Statement",
        top: "Textured top or stylish shirt",
        bottom: "Dark jeans or flowing skirt",
        layer: "Casual jacket",
        shoes: "Ankle boots or fashionable flats",
        accessories: "Shoulder bag and layered jewellery",
      },
    ];
  }

  if (value.includes("sport") || value.includes("gym") || value.includes("workout")) {
    return [
      {
        name: "Active Essentials",
        top: "Breathable training top",
        bottom: "Leggings or training shorts",
        layer: "Lightweight zip-up jacket",
        shoes: "Supportive training shoes",
        accessories: "Sports watch and water bottle",
      },
      {
        name: "Athleisure",
        top: "Relaxed performance T-shirt",
        bottom: "Joggers or stretch trousers",
        layer: "Zip hoodie",
        shoes: "Comfortable sneakers",
        accessories: "Cap or compact backpack",
      },
      {
        name: "Light Movement",
        top: "Soft, breathable tee",
        bottom: "Flexible track pants",
        layer: "Light sweatshirt",
        shoes: "Walking or running shoes",
        accessories: "Small gym bag",
      },
    ];
  }

  return [
    {
      name: "Everyday Classic",
      top: "Well-fitting T-shirt or casual blouse",
      bottom: "Straight-leg jeans or relaxed trousers",
      layer: "Denim jacket or lightweight cardigan",
      shoes: "White sneakers or comfortable flats",
      accessories: "Tote bag and simple jewellery",
    },
    {
      name: "Effortless Chic",
      top: "Tucked-in shirt or soft knit top",
      bottom: "Wide-leg trousers or midi skirt",
      layer: "Lightweight overshirt",
      shoes: "Loafers or minimal sneakers",
      accessories: "Crossbody bag and small earrings",
    },
    {
      name: "Relaxed Weekend",
      top: "Oversized shirt or relaxed-fit tee",
      bottom: "Comfortable jeans or linen trousers",
      layer: "Casual open shirt",
      shoes: "Sneakers or flat sandals",
      accessories: "Practical bag and sunglasses",
    },
  ];
}

export function getPersonalizedOutfits({
  preferences = {},
  bodyResult = null,
  colorProfile = null,
} = {}) {
  const occasion = preferences.occasion || "Everyday wear";
  const budget = preferences.budget || "Affordable";
  const aesthetic = preferences.aesthetic || "Versatile";
  const selectedColor = preferences.colors || preferences.color;

  const defaultColors =
    !selectedColor ||
    normalize(selectedColor).includes("help me discover")
      ? DEFAULT_COLORS
      : Array.isArray(selectedColor)
        ? selectedColor
        : [selectedColor];

  const season = colorProfile?.top_season || null;
  const seasonPalette = season?.palette || [];
  const seasonNeutrals = season?.neutrals || [];
  const recommendedMetal = season?.metals?.recommended?.[0]?.name || "";
  const features = colorProfile?.extracted_features || {};

  return getOutfitTemplates(occasion).map((outfit, index) => {
    let colorSwatches = [];
    let colors = defaultColors;
    let colorTip = "";

    if (season && seasonPalette.length > 0) {
      const p1 = seasonPalette[index % seasonPalette.length];
      const p2 = seasonPalette[(index + 3) % seasonPalette.length];
      const n1 =
        seasonNeutrals.length > 0
          ? seasonNeutrals[index % seasonNeutrals.length]
          : null;
      colorSwatches = [p1, p2, n1].filter(Boolean);
      colors = colorSwatches.map((item) => item.name);
      colorTip =
        `Built from your estimated ${season.name} palette` +
        (features.undertone ? ` (${features.undertone} undertone` : "") +
        (features.contrast ? `, ${features.contrast} contrast)` : features.undertone ? ")" : "") +
        (recommendedMetal ? `. Pair with ${recommendedMetal} accents.` : ".");
    }

    return {
      ...outfit,
      id: String(index + 1),
      occasion,
      budget,
      aesthetic,
      colors,
      colorSwatches,
      colorSeasonName: season?.name || "",
      colorTip,
      bodyTip: getFitTip(getBodyShape(bodyResult)),
      budgetTip: normalize(budget).includes("premium")
        ? "Prioritise durable fabrics and versatile pieces you will wear often."
        : "Choose versatile basics that can be mixed and matched across several outfits.",
    };
  });
}
