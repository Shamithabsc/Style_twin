const STORAGE_KEY = "veyra_style_twin_color_profiles_v1";
const MAX_SAVED = 8;

export function getSavedColorProfiles() {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function getLatestSavedColorProfile() {
  const list = getSavedColorProfiles();
  return list.length > 0 ? list[0] : null;
}

export function saveColorProfile(colorResult, customLabel = "") {
  if (!colorResult || !colorResult.top_season) return getSavedColorProfiles();

  const savedAt = new Date().toISOString();
  const id = `cp_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
  const entry = {
    savedId: id,
    savedAt,
    label:
      customLabel.trim() ||
      `${colorResult.top_season.name} (${new Date(savedAt).toLocaleDateString()})`,
    // Strip heavy polygon arrays when storing? Keep them small (already tiny <2KB)
    result: colorResult,
  };

  const existing = getSavedColorProfiles();
  const next = [entry, ...existing].slice(0, MAX_SAVED);

  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  } catch {
    // Fallback if storage quota is tight
    const trimmed = next.slice(0, 3);
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(trimmed));
    return trimmed;
  }

  return next;
}

export function deleteSavedColorProfile(savedId) {
  const next = getSavedColorProfiles().filter(
    (entry) => entry.savedId !== savedId
  );
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  } catch {
    // Ignore storage write errors
  }
  return next;
}

export function getContrastTextColor(hex) {
  if (!hex || typeof hex !== "string") return "#2b2321";
  const clean = hex.replace("#", "").trim();
  if (clean.length !== 6) return "#2b2321";
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  const luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
  return luminance > 0.6 ? "#2b2321" : "#FFFFFF";
}

export function formatPaletteSummaryText(colorResult) {
  if (!colorResult?.top_season) return "";
  const f = colorResult.extracted_features || {};
  const s = colorResult.top_season;
  const alts = (colorResult.alternatives || [])
    .map((a) => `${a.name} (${a.score}/100)`)
    .join(", ");

  const paletteLines = (s.palette || [])
    .map((c) => `- ${c.name} (${c.hex}) [${c.role}]`)
    .join("\n");
  const neutralLines = (s.neutrals || [])
    .map((c) => `- ${c.name} (${c.hex})`)
    .join("\n");
  const metalNames = (s.metals?.recommended || [])
    .map((m) => m.name)
    .join(", ");
  const lipNames = (s.makeup?.lipstick || [])
    .map((m) => `${m.name} (${m.hex})`)
    .join(", ");
  const blushNames = (s.makeup?.blush || [])
    .map((m) => `${m.name} (${m.hex})`)
    .join(", ");

  return [
    `Your Style Twin / Veyra — Personal Color Analysis Estimate`,
    `Top Season: ${s.name} (${s.score}/100)`,
    `Family: ${f.seasonal_family || s.family}`,
    `Undertone: ${f.undertone || "—"} | Depth: ${f.depth || "—"} | Chroma: ${f.chroma || "—"} | Contrast: ${f.contrast || "—"}`,
    alts ? `Close Alternatives: ${alts}` : "",
    ``,
    `Key Clothing Palette:`,
    paletteLines,
    ``,
    `Core Neutrals:`,
    neutralLines,
    ``,
    `Recommended Metals: ${metalNames}`,
    `Lipstick Shades: ${lipNames}`,
    `Blush Shades: ${blushNames}`,
    ``,
    `Note: Rule-based photo estimate; lighting, filters, and makeup may affect results.`,
  ]
    .filter((line) => line !== undefined)
    .join("\n");
}
