"""Lizenzhinweise für das Fenster „Über Kaderkompass“ (THIRD_PARTY_LICENSES.txt, erzeugt von tools/third_party.py)."""
import os
import sys

NOTICES = 'THIRD_PARTY_LICENSES.txt'
SOURCE_NOTICES = NOTICES if sys.platform == 'win32' else 'THIRD_PARTY_LICENSES-linux.txt'   # im Projektordner


def notices_path():
    """Gepackt liegt die Datei im Entpackordner von PyInstaller (immer als THIRD_PARTY_LICENSES.txt), sonst im
    Projektordner über dem Paket (unter Linux THIRD_PARTY_LICENSES-linux.txt)."""
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, NOTICES)
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), SOURCE_NOTICES)


def notices_text(path=None):
    """Inhalt der Lizenzliste oder None, wenn die Datei fehlt oder nicht lesbar ist."""
    try:
        with open(path or notices_path(), encoding='utf-8') as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError):
        return None
