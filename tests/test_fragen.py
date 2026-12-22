"""tools/fragen.py: die Druckseite mit den offenen Fragen."""
import html
import re
import subprocess
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "tools"))

import daten as werkzeug      # noqa: E402
import fragen                 # noqa: E402

BEISPIEL = """# Titel
Status: *klären* = offen

| Kürzel | Datei |
| --- | --- |
| XY | `quellen/xy.pdf` |

## Teil A

| ID | Dokument und Stelle | Bisher | Status | Entscheidung vom Owner |
| --- | --- | --- | --- | --- |
| A-K-01 | XY S. 1 | „a“ <b> & c | klären | Als Frage an Sensei notieren |
| A-K-02 | XY S. 2 | fertig | sicher | |

## Teil B

| ID | Video | Status | Entscheidung vom Owner |
| --- | --- | --- | --- |
| V-01 | Kapitel 3 | klären | aus XY übernehmen |
| V-02 | Kapitel 4 | erledigt | |
"""


def test_nur_offene_mit_den_spalten_ihrer_tabelle():
    offen, dokumente = fragen.lesen(BEISPIEL)
    assert dokumente == [("XY", "`quellen/xy.pdf`")]
    assert offen == [
        fragen.Frage("A-K-01", "Teil A", [("Dokument und Stelle", "XY S. 1"), ("Bisher", "„a“ <b> & c")]),
        fragen.Frage("V-01", "Teil B", [("Video", "Kapitel 3"), ("Entscheidung vom Owner", "aus XY übernehmen")])]


def test_seite_maskiert_und_hat_platz_fuer_antworten():
    seite = fragen.seite(*fragen.lesen(BEISPIEL), "2026.11.0")
    assert "„a“ &lt;b&gt; &amp; c" in seite and "<code>quellen/xy.pdf</code>" in seite
    assert seite.count('class="antwort"') == 2 and "2 Fragen" in seite


def test_alle_offenen_fragen_des_repos(tmp_path):
    """Jede Zeile mit Status „klären“ steht auf der Seite, wortgleich, und nichts lädt aus dem Netz."""
    ziel = tmp_path / "neu" / "fragen.html"
    subprocess.run([sys.executable, str(WURZEL / "tools" / "fragen.py"), str(ziel)], check=True, capture_output=True)
    seite = ziel.read_text(encoding="utf-8")

    quelle = (WURZEL / "KORREKTUREN.md").read_text(encoding="utf-8")
    soll = re.findall(r"^\| *([A-Z]-[A-Z0-9-]+) *\|.*\| *klären *\|", quelle, re.M)
    assert soll and re.findall(r'<div class="id">(.*?)</div>', seite) == soll
    for zeile in re.findall(r"^\|.*\| *klären *\|.*$", quelle, re.M):
        for zelle in fragen.zellen_von(zeile):
            text = re.sub(r"`(.*?)`", r"<code>\1</code>", html.escape(zelle))
            steht_da = f">{text}</dd>" in seite or f">{text}</div>" in seite
            assert steht_da or zelle in ("", fragen.OFFEN) or fragen.NUR_NOTIZ.fullmatch(zelle), zelle
    assert {i for i, status in werkzeug.korrekturen().items() if status == "klären"} <= set(soll)
    assert not re.search(r"""(?:src|href)=|@import|url\(|https?://""", seite)
