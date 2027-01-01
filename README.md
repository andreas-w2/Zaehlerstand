# Zählerstand

Zählerstand ist eine Home-Assistant-Integration zur Erfassung und Verwaltung von Zählerständen. Die Daten werden lokal in SQLite gespeichert. Eine Lovelace-Card bietet die Erfassung, Anzeige, Bearbeitung und Löschung der Einträge. Drei Sensor-Entitäten stellen die Werte für das Home-Assistant-Energie-Dashboard bereit.

## Enthaltene Funktionen

- Lovelace-Card mit den Feldern Datum, Zähler 0788, Zähler 0374, Gas und Anmerkung
- Datum und alle drei Zählerstände sind Pflichtfelder; die Anmerkung ist optional
- Zähler 0788 und Zähler 0374 in kWh, Gas in m³
- Eintragsliste mit Bearbeiten- und Löschen-Funktion; Löschen verlangt eine Sicherheitsabfrage
- Lokale SQLite-Speicherung unter `<config>/.storage/zaehlerstand.sqlite3`
- Automatische Aktualisierung der Sensoren bei neuen, geänderten und gelöschten Einträgen
- Sensor für Zähler 0788 und Zähler 0374 mit `device_class: energy` und `kWh`
- Sensor für Gas mit `device_class: gas` und `m³`
- Deutsch und Englisch in der Card

## Installation über HACS / Marketplace

**Voraussetzung:** Das GitHub-Repository muss für HACS/Marketplace öffentlich sein.

1. Die Repository-URL `https://github.com/andreas-w2/Zaehlerstand` als **Integration** im Marketplace oder in HACS hinzufügen.
2. **Zählerstand** installieren.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** die Integration **Zählerstand** auswählen.
4. Home Assistant bei Bedarf neu starten.

Die Integration bringt ihre JavaScript-Card selbst mit. Es sind keine separat eingetragenen Dashboard-Ressourcen und kein manuelles Kopieren des `www`-Verzeichnisses erforderlich.

## Installation aus der ZIP-Datei

Das Installations-ZIP liegt unter `dist/zaehlerstand.zip`.

1. Die ZIP-Datei entpacken.
2. Den Ordner `custom_components/zaehlerstand` nach `<config>/custom_components/zaehlerstand` kopieren.
3. Home Assistant neu starten.
4. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** die Integration **Zählerstand** auswählen.

## Lovelace-Card verwenden

Die Integration lädt die Card automatisch als JavaScript-Modul. Zum Verwenden muss sie nur noch dem Dashboard hinzugefügt werden, zum Beispiel per YAML:

```yaml
type: custom:zaehlerstand-card
```

Optionale Konfiguration:

```yaml
type: custom:zaehlerstand-card
title: Meine Zählerstände
background_color: "#e8f4fd"
width: 100%
grid_columns: full
```

Die Card bietet ein Formular zum Anlegen und Bearbeiten sowie eine nach Datum sortierte Eintragsliste. Beim Bearbeiten werden die vorhandenen Werte in das Formular geladen. Beim Löschen ist eine Sicherheitsabfrage erforderlich.

## Energie-Dashboard

Die Integration erstellt drei Sensor-Entitäten:

| Sensor | Gerätetyp | Einheit | Statistik-Klasse |
| --- | --- | --- | --- |
| Zählerstand 0788 | `energy` | `kWh` | `total` |
| Zählerstand 0374 | `energy` | `kWh` | `total` |
| Zählerstand Gas | `gas` | `m³` | `total` |

Die Sensoren können unter **Einstellungen → Dashboards → Energy** an der passenden Stelle für Strom oder Gas ausgewählt werden. `total` wird verwendet, weil nachträgliche Korrekturen auch fallende Zählerwerte ermöglichen können.

Jeder Sensor zeigt den Wert des Eintrags mit dem spätesten Datum. Bei mehreren Einträgen mit demselben Datum wird der zuletzt aktualisierte Eintrag verwendet. Das Datum und die Eintrags-ID sind als Sensor-Attribute verfügbar. Neue, geänderte und gelöschte Einträge aktualisieren die Sensoren automatisch.

## Daten und Löschverhalten

- Alle Einträge bleiben in SQLite erhalten; es gibt keinen automatisierten Löschjob.
- Datum und Zählerstände müssen gültig sein. Zählerwerte müssen endliche, nicht negative Zahlen sein.
- Die Anmerkung kann leer bleiben.
- Einzelne Einträge können bearbeitet oder nach Bestätigung gelöscht werden.
- Eine Neukonfiguration oder ein Neustart löscht die Daten nicht.

## Repository-Struktur für HACS / Marketplace

- `hacs.json` enthält die HACS-Metadaten.
- `custom_components/zaehlerstand` enthält die vollständige Integration.
- `custom_components/zaehlerstand/www` enthält die Lovelace-Card.
- `dist/zaehlerstand.zip` enthält die installierbare Integration.
- Pro Repository wird nur eine Integration verwaltet.

## Tests

Die Tests der SQLite-Schicht und der Repository-Struktur verwenden nur die Python-Standardbibliothek:

```bash
python3 -m unittest discover -s tests -v
```

Die JavaScript-Dateien können zusätzlich syntaktisch geprüft werden:

```bash
for file in custom_components/zaehlerstand/www/*.js; do node --check "$file"; done
```
