# Changelog

## [Unreleased]

### Neu

- Lernpakete: Video-Bundles mit eigenen Techniken (Aufbau in `tools/lernpakete.md`). Die Pakete liegen
  nicht im Repo, sondern bei den Bundle-Geheimnissen. `tools/paket.py` prüft sie (auch `tools/daten.py`), schreibt ihren Inhalt als JSON und macht
  aus Untertiteln einen Entwurf. `tools/bundle.py` baut sie wie ein Bundle und legt die Techniken
  verschlüsselt als `inhalt.mvb` dazu. Sie stehen nicht in `mitori-daten.json` und nicht im Heft.
- `tools/paket.py vorschau <id>`: drei Standbilder je Technik und eine `index.html`, um die Zeiten eines
  Lernpaket-Entwurfs am Video zu prüfen.
- Lernpakete mit Untertiteln: `untertitel` je Video im Paket; `tools/bundle.py` legt jede Spur als WebVTT
  verschlüsselt dazu (SRT wird umgewandelt), das Manifest nennt sie am Video.
- `tools/bundle.py luecken` nennt ausgegebene Codes, die nicht im Manifest stehen (gesperrt oder aus einem
  abgebrochenen Lauf): Datei und Zeile, nie den Code. Ändert nichts.
- `tools/fragen.py` schreibt die Fragen an den Sensei (Einträge in `KORREKTUREN.md` mit Status „klären“ oder der Notiz
  „Als Frage an Sensei notieren“) als Druckseite mit Platz für die Antworten.
- `KORREKTUREN.md` kennt den Status „beantwortet“: Antwort eingetragen, Daten noch zu ändern. `tools/daten.py` lässt die
  ID so lange in den Daten, `tools/fragen.py` druckt die Frage nicht mehr.

### Behoben

- `tools/bundle.py codes` gibt keinen Code mehr aus, der nicht gilt: Er kommt erst ins Manifest, dann in die
  Liste. Vorher waren nach einem Abbruch (z. B. Zeitlimit in mitori-tools) Codes in der Liste, die nichts
  öffnen; `luecken` findet sie. Bau und Hochladen verlieren auch keine Codes und Sperren mehr, die währenddessen
  dazukamen. Fehlt der Schlüssel eines gebauten Bundles, hält das Werkzeug an, statt einen neuen anzulegen.
- `tools/bundle.py build` mit unbekanntem Namen nennt die gültigen, statt mit einem Traceback abzubrechen.
- `tools/bundle.py build` läuft auch, wenn das Manifest ein Bundle nennt, das `tools/bundles.yaml` nicht mehr hat.
  Auch `hochladen` geht dann weiter, und `stand` zeigt das Bundle: Seine Codes gelten weiter.
- `tools/bundle.py` hält an, wenn `manifest.json` fehlt, aber Code-Listen da sind. Vorher fing es leer an, und das
  nächste Hochladen machte alle ausgegebenen Codes ungültig.
- Ein zweites `tools/bundle.py hochladen` wartet auf das erste. Vorher konnte das ältere Manifest das neuere ersetzen.
- `tools/kapitel.py` behält bei einem neuen Lauf den Beschnitt eines Videos und seinen Prüfvermerk
  (`pruefen_beschnitt`), die von Hand gesetzt sind (mitori-tools, Beschnitt). Vorher schrieb es den
  Beschnitt aus seinen Konstanten zurück, und ein für ein Video abgetrennter Block hing wieder am
  gemeinsamen Anker.
- `tools/kapitel.py` behält bei einem neuen Lauf jede Stelle ohne `pruefen: true`, auch die in mitori-tools
  korrigierten. Vorher überschrieb es alle Zeiten. `--nur <video> --neu` erkennt alle neu, für ein Video mit neuer Zeitlinie.
- `tools/kapitel.py` liest ein ersetztes Video neu. Vorher kamen die Texte der alten Datei aus dem Zwischenspeicher.
- `tools/kapitel.py --nur` mit unbekanntem Video endet mit einem Fehler und nennt die gültigen.

## [2026.11.1] — 2026-11-07

Die Programme haben jetzt englische Texte, und die Videos lassen sich für den Download vorbereiten.
An den deutschen Texten ändert sich nichts.

### Neu

- Alle Texte der Programmdaten auf Englisch: Bezeichnungen, Kommentare zu Shinki Toho, Glossar.
  `mitori-daten.json` trägt sie als zusätzliche Felder (`x_en`). Wo der Text gleich bleibt (meist
  japanische Namen), steht nur das deutsche Feld.
- `tools/uebersetzung.py` schreibt eine Seite mit beiden Sprachen nebeneinander zum Gegenprüfen.
  Das Werkzeug nennt dabei auch andere Fehler in den Daten.
- `tools/bundle.py` bereitet die Videos verschlüsselt für den Download per Lizenz vor. Die Videos
  werden statisch auf einem Webserver liegen. Das Manifest mit ihren Adressen und den Schnittpunkten
  je Technik erzeugt `bundle.py`, `bundle.py hochladen` legt es als Paket auf Gitea ab. Hochgeladen
  ist noch nichts.
- Offene Frage S-16: Welche Techniken prüft Shoden?

### Hinweis

- Die englischen Texte sind eine erste Übersetzung und noch nicht gegengelesen.
- `bundle.py` bricht ab, statt ein abgeschnittenes Video, falsche Schnittpunkte oder ein
  unvollständiges Manifest auszuliefern.

## [2026.11.0] — 2026-11-05

Der erste getaggte Datenstand, seit die Daten in einem eigenen Repo liegen. Die Programme selbst sind
unverändert.

### Neu

- Datenstand in der Datei `STAND`. App und Heft zeigen ihn an, so fällt auf, wenn beide
  verschiedene Daten haben.

### Verbessert

- Das Repo enthält nur noch Daten: Der Stil Shinki liegt jetzt in `mitori-app`.
- Die Bundle-Tests laufen in der CI, die Platzhalter-Tests sind weg.

### Hinweis

- `quellen/shinki-news/` ist entfernt. Kein Werkzeug las die PDF.
