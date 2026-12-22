"""tools/kapitel.py: ein neuer Lauf behält, was von Hand am Video steht."""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("kapitel", WURZEL / "tools" / "kapitel.py")
kapitel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kapitel)

STANDARD = kapitel.BESCHNITT["aikido"]
VON_HAND = {"hoehe": 478, "y": 70, "h": 360, "verhaeltnis": round(768 / 360, 4)}


def lauf(schluessel):
    """Was ein Lauf für ein Video schreibt: Beschnitt aus den Konstanten, neue Kapitel."""
    return {"datei": "Aikido/5. Kyu.mkv", "beschnitt": STANDARD, "kapitel": [{"id": schluessel, "von": 1, "bis": 2}]}


def test_beschnitt_von_hand_bleibt():
    # mitori-tools (Beschnitt) korrigiert den Streifen und setzt pruefen_beschnitt.
    alt = {"aikido/k5": {"datei": "Aikido/5. Kyu.mkv", "pruefen_beschnitt": True, "beschnitt": VON_HAND,
                         "kapitel": [{"id": "alt", "von": 0, "bis": 1}]}}
    neu = kapitel.zusammenfuehren(alt, {"aikido/k5": lauf("neu")})
    v = neu["aikido/k5"]
    assert v["beschnitt"] == VON_HAND
    assert v["pruefen_beschnitt"] is True
    assert v["kapitel"] == [{"id": "neu", "von": 1, "bis": 2}]
    assert list(v) == ["datei", "pruefen_beschnitt", "beschnitt", "kapitel"]


def test_geteilter_beschnitt_bleibt_geteilt():
    # Zwei Videos auf einem Anker (&id001 / *id001): nach dem Lauf weiter dasselbe Objekt.
    block = dict(VON_HAND)
    alt = {"aikido/k5": {"datei": "a", "beschnitt": block, "kapitel": []},
           "aikido/k4": {"datei": "b", "beschnitt": block, "kapitel": []}}
    neu = kapitel.zusammenfuehren(alt, {"aikido/k5": lauf("x")})
    assert neu["aikido/k5"]["beschnitt"] is neu["aikido/k4"]["beschnitt"]


def test_neues_video_bekommt_standard():
    neu = kapitel.zusammenfuehren({}, {"aikido/k5": lauf("x")})
    assert neu["aikido/k5"]["beschnitt"] == STANDARD
    assert list(neu["aikido/k5"]) == ["datei", "beschnitt", "kapitel"]


def test_ersetztes_video_wird_neu_gelesen(tmp_path):
    """Neu gemastert, gleicher Name: Größe oder Änderungszeit ergeben einen anderen Platz im Zwischenspeicher."""
    video = tmp_path / "5. Kyu.mkv"
    video.write_bytes(b"alt")
    os.utime(video, ns=(1, 1))
    alt = kapitel.cache_datei(video, 1.5)
    assert kapitel.cache_datei(video, 1.5) == alt != kapitel.cache_datei(video, 3.0)

    os.utime(video, ns=(2, 2))
    neue_zeit = kapitel.cache_datei(video, 1.5)
    video.write_bytes(b"laenger")
    os.utime(video, ns=(1, 1))
    assert len({alt, neue_zeit, kapitel.cache_datei(video, 1.5)}) == 3


def test_lies_bild_nimmt_nach_dem_tausch_nicht_den_alten_text(tmp_path, monkeypatch):
    """Mit Attrappen für ffmpeg, tesseract und magick: Der Text kommt aus der Datei, die jetzt da liegt."""
    video = tmp_path / "5. Kyu.mkv"
    monkeypatch.setattr(kapitel, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(kapitel.subprocess, "run", lambda *a, **k: type("R", (), {"stdout": "0.5"}))
    monkeypatch.setattr(kapitel, "ocr", lambda bild, psm: video.read_text())
    video.write_text("Ikkyo")
    assert kapitel.lies_bild(video, 1.5)["unten"] == "Ikkyo"
    video.write_text("Shiho-nage")
    assert kapitel.lies_bild(video, 1.5)["unten"] == "Shiho-nage"


def test_unbekanntes_nur_ist_ein_fehler():
    """Ein Tippfehler bei --nur lief sonst durch und meldete 0 Einträge."""
    lauf_ = subprocess.run([sys.executable, str(WURZEL / "tools" / "kapitel.py"), "--zeigen", "--nur", "aikido/k9"],
                           capture_output=True, text=True)
    assert lauf_.returncode != 0
    assert "aikido/k9" in lauf_.stderr and "aikido/k5" in lauf_.stderr
