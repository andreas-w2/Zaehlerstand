# Anleitung für die Zählerstand-Card

Die Integration lädt die Card automatisch als JavaScript-Modul. Es sind keine separat eingetragenen Dashboard-Ressourcen erforderlich.

## Grundkonfiguration

```yaml
type: custom:zaehlerstand-card
```

## Optionale Darstellung

```yaml
type: custom:zaehlerstand-card
title: Zählerstände
background_color: "#fff4e5"
width: 100%
grid_columns: 6
```

- `title`: individueller Kartentitel
- `background_color`: Hintergrundfarbe als CSS-Farbwert
- `width`: CSS-Breite, zum Beispiel `100%`, `800px` oder `full`
- `grid_columns`: optionale Spaltenanzahl in der Sections-Ansicht, von `1` bis `12` oder `full`

## Funktionen

- **Datum**, **Zähler 0788**, **Zähler 0374** und **Gas** sind Pflichtfelder.
- **Anmerkung** ist optional.
- **Eintrag speichern** legt einen neuen Datensatz an.
- **Bearbeiten** lädt einen vorhandenen Datensatz in das Formular; **Änderungen speichern** aktualisiert ihn.
- **Abbrechen** beendet den Bearbeitungsmodus ohne Speichern.
- **Löschen** entfernt einen Datensatz nach einer Sicherheitsabfrage.

Die Eintragsliste ist standardmäßig nach Datum absteigend sortiert. Die drei Home-Assistant-Sensoren verwenden den Eintrag mit dem spätesten Datum; bei gleichem Datum zählt der zuletzt aktualisierte Eintrag.
