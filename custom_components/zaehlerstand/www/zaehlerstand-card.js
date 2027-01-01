import {
  applyCardConfig,
  cardGridOptions,
  cardStyles,
  displayValue,
  escapeHtml,
  errorMessage,
  loadReadings,
  notifyUpdated,
  numberValue,
  t,
  today,
} from "./zaehlerstand-common.js";

class ZaehlerstandCard extends HTMLElement {
  constructor() {
    super();
    this._readings = [];
    this._editingReadingId = null;
    this._status = { message: "", error: false };
    this._onUpdated = this._onUpdated.bind(this);
  }

  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this._config = config || {};
    applyCardConfig(this, this._config);
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._loadStarted) {
      this._loadStarted = true;
      this._load();
    }
  }

  connectedCallback() {
    this.style.display = "block";
    applyCardConfig(this, this._config);
    window.addEventListener("zaehlerstand-updated", this._onUpdated);
  }

  disconnectedCallback() {
    window.removeEventListener("zaehlerstand-updated", this._onUpdated);
  }

  getCardSize() {
    return 8;
  }

  getGridOptions() {
    return cardGridOptions(this._config);
  }

  _onUpdated(event) {
    if (event.detail?.source !== this) this._load();
  }

  async _load() {
    if (!this._hass) return;
    try {
      this._readings = await loadReadings(this._hass);
      this._render();
    } catch (error) {
      this._render();
      this._showStatus(errorMessage(this._hass, error), true);
    }
  }

  _render() {
    if (!this._hass) return;
    const title = this._config?.title || t(this._hass, "title");
    const statusClass = this._status.error
      ? "zaehlerstand-status zaehlerstand-status-error"
      : "zaehlerstand-status";
    this.innerHTML = `
      <style>${cardStyles}</style>
      <div class="zaehlerstand-card">
        <div class="zaehlerstand-header"><h2>${escapeHtml(title)}</h2></div>
        <form id="zaehlerstand-form" class="zaehlerstand-form">
          <div class="zaehlerstand-field">
            <label for="zaehlerstand-date">${escapeHtml(t(this._hass, "date"))}</label>
            <input id="zaehlerstand-date" name="date" type="date" value="${today()}" required>
          </div>
          <div class="zaehlerstand-field">
            <label for="zaehlerstand-meter-0788">${escapeHtml(t(this._hass, "meter_0788"))}</label>
            <input id="zaehlerstand-meter-0788" name="meter_0788" type="number" step="any" min="0" required>
          </div>
          <div class="zaehlerstand-field">
            <label for="zaehlerstand-meter-0374">${escapeHtml(t(this._hass, "meter_0374"))}</label>
            <input id="zaehlerstand-meter-0374" name="meter_0374" type="number" step="any" min="0" required>
          </div>
          <div class="zaehlerstand-field">
            <label for="zaehlerstand-gas">${escapeHtml(t(this._hass, "gas"))}</label>
            <input id="zaehlerstand-gas" name="gas" type="number" step="any" min="0" required>
          </div>
          <div class="zaehlerstand-field">
            <label for="zaehlerstand-note">${escapeHtml(t(this._hass, "note"))}</label>
            <input id="zaehlerstand-note" name="note" type="text">
          </div>
          <div class="zaehlerstand-actions">
            <button id="zaehlerstand-submit" class="zaehlerstand-primary" type="submit">${escapeHtml(t(this._hass, "add_record"))}</button>
            <button id="zaehlerstand-cancel" class="zaehlerstand-secondary" type="button" hidden>${escapeHtml(t(this._hass, "cancel"))}</button>
          </div>
        </form>
        <div id="zaehlerstand-readings">${this._renderReadings()}</div>
        <div class="${statusClass}" role="status">${escapeHtml(this._status.message)}</div>
      </div>`;
    this._bindEvents();
  }

  _renderReadings() {
    if (this._readings.length === 0) {
      return `<div class="zaehlerstand-empty">${escapeHtml(t(this._hass, "no_records"))}</div>`;
    }
    const rows = this._readings.map((reading) => `
      <tr>
        <td>${escapeHtml(displayValue(reading.date))}</td>
        <td>${escapeHtml(displayValue(reading.meter_0788))}</td>
        <td>${escapeHtml(displayValue(reading.meter_0374))}</td>
        <td>${escapeHtml(displayValue(reading.gas))}</td>
        <td>${escapeHtml(displayValue(reading.note))}</td>
        <td class="zaehlerstand-row-actions">
          <button type="button" class="zaehlerstand-secondary" data-reading-action="edit" data-reading-id="${reading.id}">${escapeHtml(t(this._hass, "edit"))}</button>
          <button type="button" class="zaehlerstand-danger" data-reading-action="delete" data-reading-id="${reading.id}">${escapeHtml(t(this._hass, "delete"))}</button>
        </td>
      </tr>`).join("");
    return `
      <div class="zaehlerstand-table-wrap">
        <table class="zaehlerstand-table">
          <thead><tr>
            <th>${escapeHtml(t(this._hass, "date"))}</th>
            <th>${escapeHtml(t(this._hass, "meter_0788"))}</th>
            <th>${escapeHtml(t(this._hass, "meter_0374"))}</th>
            <th>${escapeHtml(t(this._hass, "gas"))}</th>
            <th>${escapeHtml(t(this._hass, "note"))}</th>
            <th>${escapeHtml(t(this._hass, "actions"))}</th>
          </tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`;
  }

  _bindEvents() {
    this.querySelector("#zaehlerstand-form")?.addEventListener("submit", (event) => {
      event.preventDefault();
      this._save();
    });
    this.querySelector("#zaehlerstand-cancel")?.addEventListener("click", () => this._resetForm());
    this.querySelectorAll("[data-reading-action]").forEach((button) => {
      button.addEventListener("click", () => {
        const reading = this._readings.find((item) => String(item.id) === button.dataset.readingId);
        if (!reading) return;
        if (button.dataset.readingAction === "edit") {
          this._editReading(reading);
        } else {
          this._deleteReading(reading);
        }
      });
    });
  }

  _editReading(reading) {
    this._editingReadingId = reading.id;
    const form = this.querySelector("#zaehlerstand-form");
    const values = {
      date: reading.date,
      meter_0788: reading.meter_0788,
      meter_0374: reading.meter_0374,
      gas: reading.gas,
      note: reading.note,
    };
    for (const [name, value] of Object.entries(values)) {
      const element = form.elements.namedItem(name);
      if (element) element.value = value ?? "";
    }
    const submit = this.querySelector("#zaehlerstand-submit");
    if (submit) submit.textContent = t(this._hass, "save");
    const cancel = this.querySelector("#zaehlerstand-cancel");
    if (cancel) cancel.hidden = false;
    form.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  _resetForm() {
    this._editingReadingId = null;
    const form = this.querySelector("#zaehlerstand-form");
    if (form) {
      form.reset();
      form.elements.namedItem("date").value = today();
    }
    const submit = this.querySelector("#zaehlerstand-submit");
    if (submit) submit.textContent = t(this._hass, "add_record");
    const cancel = this.querySelector("#zaehlerstand-cancel");
    if (cancel) cancel.hidden = true;
  }

  _formData() {
    const form = this.querySelector("#zaehlerstand-form");
    const value = (name) => form.elements.namedItem(name).value;
    return {
      date: value("date").trim() || null,
      meter_0788: numberValue(value("meter_0788")),
      meter_0374: numberValue(value("meter_0374")),
      gas: numberValue(value("gas")),
      note: value("note").trim() || null,
    };
  }

  async _save() {
    const editingId = this._editingReadingId;
    const payload = this._formData();
    try {
      if (editingId) {
        await this._hass.callWS({
          type: "zaehlerstand/reading_update",
          reading_id: editingId,
          ...payload,
        });
      } else {
        await this._hass.callWS({
          type: "zaehlerstand/reading_create",
          ...payload,
        });
      }
      this._resetForm();
      this._showStatus(t(this._hass, "saved"));
      notifyUpdated(this);
      await this._load();
    } catch (error) {
      this._showStatus(errorMessage(this._hass, error), true);
    }
  }

  async _deleteReading(reading) {
    if (!window.confirm(t(this._hass, "confirm_delete"))) return;
    try {
      await this._hass.callWS({
        type: "zaehlerstand/reading_delete",
        reading_id: reading.id,
        confirm: true,
      });
      if (this._editingReadingId === reading.id) this._resetForm();
      this._showStatus(t(this._hass, "deleted"));
      notifyUpdated(this);
      await this._load();
    } catch (error) {
      this._showStatus(errorMessage(this._hass, error), true);
    }
  }

  _showStatus(message, error = false) {
    this._status = { message, error };
    const element = this.querySelector(".zaehlerstand-status");
    if (element) {
      element.textContent = message;
      element.className = error
        ? "zaehlerstand-status zaehlerstand-status-error"
        : "zaehlerstand-status";
    }
  }
}

customElements.define("zaehlerstand-card", ZaehlerstandCard);
window.customCards = window.customCards || [];
window.customCards.push({
  type: "zaehlerstand-card",
  name: "Zählerstand",
  description: "Erfassung, Anzeige, Bearbeitung und Löschung von Zählerständen",
});
