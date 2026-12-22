#!/usr/bin/env python3
"""Schreibt die offenen Fragen an den Sensei als Druckseite, aus KORREKTUREN.md: jeder Eintrag mit Status „klären“
und jeder, den der Owner als Frage oder Bitte an den Sensei vermerkt hat, solange er nicht beantwortet oder
erledigt ist.

Aufruf aus dem Projektordner:  python3 tools/fragen.py [AUSGABE.html]     (Standard build/fragen.html)

Die Seite stellt nur zusammen: Texte und Spaltennamen stehen da wie in KORREKTUREN.md. Je Frage bleibt Platz
für die Antwort. Offline lesbar, ohne Anfragen nach außen; ausdrucken (A4) oder als PDF verschicken.
"""
import argparse
import html
import re
import sys
from pathlib import Path
from typing import NamedTuple

import daten

QUELLE = daten.WURZEL / "KORREKTUREN.md"
ZIEL = daten.WURZEL / "build" / "fragen.html"
OFFEN = "klären"
FERTIG = {"beantwortet", "erledigt"}
STATUS = "Status"
KUERZEL = "Kürzel"      # Kopf der Tabelle mit den Dokumenten
ID = re.compile(r"[A-Z]-[A-Z0-9-]+")
# Notiz des Owners für sich selbst; sagt dem Sensei nichts.
NUR_NOTIZ = re.compile(r"Als (Frage|Bitte) an Sensei notieren")

# Kante, helles Thema „Leinen“ (Kante/tokens/palette.json), hier kopiert wie in uebersetzung.py: Die Seite soll
# ohne Netz gehen. Im Druck fällt der Grund weg, Papier ist weiß.
STIL = """
:root { --bg-void: #f0e9d6; --bg1: #fbf8ee; --bg2: #d3c8ac; --bg-panel: #f7f2e4; --fg1: #3c3836; --fg2: #665c54;
  --cyan: #0f6b66;
  --mono: "JetBrains Mono", "Fira Code", "Cascadia Code", Consolas, monospace;
  --kopf: Rajdhani, system-ui, sans-serif;
  --text: system-ui, "Noto Sans CJK JP", "Hiragino Sans", "Yu Gothic", sans-serif; }
@page { size: A4; margin: 15mm; }
* { box-sizing: border-box; }
body { margin: 0 auto; max-width: 56rem; padding: 24px 20px 48px; background: var(--bg-void); color: var(--fg1);
  font: 15px/1.45 var(--text); }
h1, h2 { font-family: var(--kopf); font-weight: 600; text-transform: uppercase; letter-spacing: .08em; margin: 0; }
h1 { font-size: 26px; }
h2 { font-size: 20px; margin: 28px 0 10px; break-after: avoid; }
.stand, .id, dt { font-family: var(--mono); font-size: 12px; }
.stand, dt { color: var(--fg2); }
code { font-family: var(--mono); font-size: .9em; }
.frage { background: var(--bg-panel); border: 1px solid var(--bg2); border-left: 3px solid var(--cyan);
  padding: 10px 14px; margin: 0 0 12px; break-inside: avoid; }
.id { color: var(--cyan); font-weight: 700; }
dl { display: grid; grid-template-columns: 11rem 1fr; gap: 4px 12px; margin: 6px 0 0; }
dt { padding-top: 2px; }
dd { margin: 0; overflow-wrap: anywhere; }
.antwort { margin-top: 10px; height: 26mm; background: var(--bg1); border: 1px solid var(--bg2); padding: 4px 8px;
  font: 12px var(--mono); color: var(--fg2); }
@media (max-width: 36rem) { dl { grid-template-columns: 1fr; gap: 0; } dd { margin-bottom: 6px; } }
@media print { body { max-width: none; padding: 0; background: none; font-size: 10pt; }
  .frage, .antwort { background: none; }
  .antwort { height: 20mm; } }
"""


class Frage(NamedTuple):
    id: str
    abschnitt: str
    felder: list        # [(Spaltenname, Text)] ohne ID und Status


def zellen_von(zeile):
    """Die Zellen einer Tabellenzeile, None bei anderem Text und der Trennzeile unter dem Kopf."""
    if not zeile.startswith("|") or not zeile.strip("|- \n"):
        return None
    return [z.strip() for z in zeile.strip().removeprefix("|").removesuffix("|").split("|")]


def ist_offen(zeile):
    """Gehört der Eintrag (Spaltenname → Text) auf die Seite?"""
    status = zeile.get(STATUS)
    vermerkt = any(NUR_NOTIZ.fullmatch(wert) for wert in zeile.values())
    return status == OFFEN or (vermerkt and status not in FERTIG)


def lesen(text):
    """Offene Fragen in der Reihenfolge der Datei, dazu die Dokumente hinter den Kürzeln."""
    fragen, dokumente = [], []
    abschnitt, kopf = "", None
    for zeile in text.splitlines():
        if zeile.startswith("## "):
            abschnitt = zeile[3:].strip()
        zellen = zellen_von(zeile)
        if zellen is None:
            kopf = kopf if zeile.startswith("|") else None
            continue
        if kopf is None:
            kopf = zellen
            continue
        if kopf[0] == KUERZEL:
            dokumente.append(tuple(zellen))
            continue

        zeile_ = dict(zip(kopf, zellen))
        if not ID.fullmatch(zellen[0]) or not ist_offen(zeile_):
            continue
        felder = [(name, wert) for name, wert in list(zeile_.items())[1:]
                  if name != STATUS and wert and not NUR_NOTIZ.fullmatch(wert)]
        fragen.append(Frage(zellen[0], abschnitt, felder))
    return fragen, dokumente


def text_html(text):
    """Text aus Markdown: maskiert, `…` als Code, *…* und **…** betont."""
    aus = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))
    return re.sub(r"\*{1,2}([^*]+)\*{1,2}", r"<em>\1</em>", aus)


def liste_html(paare):
    return "<dl>" + "".join(f"<dt>{html.escape(a)}</dt><dd>{text_html(b)}</dd>" for a, b in paare) + "</dl>"


def frage_html(frage):
    return (f'<article class="frage"><div class="id">{html.escape(frage.id)}</div>{liste_html(frage.felder)}'
            '<div class="antwort">Antwort</div></article>')


def seite(fragen, dokumente, stand):
    koerper, abschnitt = [], None
    for f in fragen:
        if f.abschnitt != abschnitt:
            abschnitt = f.abschnitt
            koerper.append(f"<h2>{html.escape(abschnitt)}</h2>")
        koerper.append(frage_html(f))
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Mitori: offene Fragen</title>
<style>{STIL}</style>
</head>
<body>
<h1>Offene Fragen zum Prüfungsprogramm</h1>
<p class="stand">Datenstand {html.escape(stand)} · {len(fragen)} Fragen</p>
<h2>Kürzel der Dokumente</h2>
{liste_html(dokumente)}
{"".join(koerper)}
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ausgabe", type=Path, nargs="?", default=ZIEL, help="Pfad der HTML-Datei")
    ziel = ap.parse_args().ausgabe
    fragen, dokumente = lesen(QUELLE.read_text(encoding="utf-8"))
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(seite(fragen, dokumente, daten.datenstand()), encoding="utf-8")
    print(f"fragen: {len(fragen)} offene Fragen → {ziel}", file=sys.stderr)


if __name__ == "__main__":
    main()
