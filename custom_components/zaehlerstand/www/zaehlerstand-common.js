const translations = {
  de: {
    title: "Zählerstände",
    date: "Datum",
    meter_0788: "Zähler 0788 (kWh)",
    meter_0374: "Zähler 0374 (kWh)",
    gas: "Gas (m³)",
    note: "Anmerkung (optional)",
    add_record: "Eintrag speichern",
    save: "Änderungen speichern",
    cancel: "Abbrechen",
    edit: "Bearbeiten",
    delete: "Löschen",
    actions: "Aktionen",
    no_records: "Noch keine Einträge vorhanden.",
    saved: "Gespeichert.",
    deleted: "Eintrag gelöscht.",
    confirm_delete: "Eintrag wirklich löschen?",
    error: "Fehler",
  },
  en: {
    title: "Meter readings",
    date: "Date",
    meter_0788: "Meter 0788 (kWh)",
    meter_0374: "Meter 0374 (kWh)",
    gas: "Gas (m³)",
    note: "Note (optional)",
    add_record: "Save entry",
    save: "Save changes",
    cancel: "Cancel",
    edit: "Edit",
    delete: "Delete",
    actions: "Actions",
    no_records: "No entries yet.",
    saved: "Saved.",
    deleted: "Entry deleted.",
    confirm_delete: "Delete this entry?",
    error: "Error",
  },
};

export function language(hass) {
  const value = hass?.language || hass?.locale?.language || "de";
  const lang = String(value).toLowerCase().split("-")[0];
  return translations[lang] ? lang : "de";
}

export function t(hass, key) {
  return translations[language(hass)]?.[key] || translations.de[key] || key;
}

export function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function displayValue(value) {
  return value === null || value === undefined ? "" : String(value);
}

export function numberValue(value) {
  if (value === "" || value === null || value === undefined) return null;
  return Number(value);
}

export function today() {
  const now = new Date();
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

export function applyCardConfig(card, config = {}) {
  const background = config.background_color ?? config.backgroundColor;
  if (background) {
    card.style.setProperty("--zaehlerstand-background", background);
    card.style.backgroundColor = background;
  } else {
    card.style.removeProperty("--zaehlerstand-background");
    card.style.removeProperty("background-color");
  }
  const width = config.width ?? config.card_width ?? "100%";
  card.style.width = width === "full" ? "100%" : String(width);
}

export function cardGridOptions(config = {}) {
  const columns = config.grid_columns ?? config.gridColumns;
  if (columns !== undefined && columns !== null && columns !== "") {
    return { columns, rows: "auto" };
  }
  const width = config.width ?? config.card_width;
  if (typeof width === "string" && width.endsWith("%")) {
    const percent = Number.parseFloat(width);
    if (percent > 0 && percent < 100) {
      return {
        columns: Math.max(1, Math.min(12, Math.round((percent / 100) * 12))),
        rows: "auto",
      };
    }
  }
  return { columns: "full", rows: "auto" };
}

export function errorMessage(hass, error) {
  return error?.message || error?.error?.message || t(hass, "error");
}

export function notifyUpdated(source) {
  window.dispatchEvent(new CustomEvent("zaehlerstand-updated", { detail: { source } }));
}

export async function loadReadings(hass) {
  return hass.callWS({ type: "zaehlerstand/readings_list" });
}

export const cardStyles = `
  .zaehlerstand-card { display: block; width: 100%; background: var(--zaehlerstand-background, var(--card-background-color, #fff)); }
  .zaehlerstand-header { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 12px; }
  .zaehlerstand-header h2 { margin: 0; font-size: 20px; font-weight: 500; }
  .zaehlerstand-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; margin-bottom: 12px; }
  .zaehlerstand-field { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
  .zaehlerstand-field label { font-size: 12px; opacity: .75; }
  .zaehlerstand-field input { box-sizing: border-box; width: 100%; min-height: 40px; padding: 8px; border: 1px solid var(--divider-color, #bdbdbd); border-radius: 4px; background: var(--card-background-color, #fff); color: var(--primary-text-color, #212121); font: inherit; }
  .zaehlerstand-actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: end; }
  button { min-height: 40px; padding: 8px 14px; border: 0; border-radius: 4px; cursor: pointer; font: inherit; }
  .zaehlerstand-primary { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); }
  .zaehlerstand-secondary { background: var(--secondary-background-color, #eee); color: var(--primary-text-color, #212121); }
  .zaehlerstand-danger { background: var(--error-color, #b00020); color: #fff; }
  .zaehlerstand-status { min-height: 20px; margin: 8px 0; font-size: 13px; }
  .zaehlerstand-status-error { color: var(--error-color, #b00020); }
  .zaehlerstand-table-wrap { overflow-x: auto; }
  .zaehlerstand-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  .zaehlerstand-table th, .zaehlerstand-table td { padding: 8px; border-bottom: 1px solid var(--divider-color, #e0e0e0); text-align: left; vertical-align: top; }
  .zaehlerstand-table th { opacity: .75; white-space: nowrap; }
  .zaehlerstand-row-actions { white-space: nowrap; }
  .zaehlerstand-row-actions button { min-height: 32px; padding: 4px 8px; margin-right: 4px; }
  .zaehlerstand-empty { padding: 16px 0; opacity: .7; }
  @media (max-width: 600px) { .zaehlerstand-form { grid-template-columns: 1fr; } }
`;
