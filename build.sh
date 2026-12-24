#!/usr/bin/env bash
# Baut dist/Kaderkompass (Linux, eine Datei, ohne Konsolenfenster) und dist/Kaderkompass-linux-x86_64.tar.gz.
# Voraussetzung: .venv mit den Entwickler-Abhängigkeiten:
#   uv venv --python 3.12 .venv && uv pip install --python .venv -e ".[dev]"
# Aufruf: ./build.sh            (mit --mit-spielstand laufen auch die langsamen Tests mit echtem Spielstand)
set -euo pipefail
cd "$(dirname "$0")"
python=.venv/bin/python
if [[ ! -x $python ]]; then
    echo 'Die Umgebung .venv fehlt: uv venv --python 3.12 .venv && uv pip install --python .venv -e ".[dev]"' >&2
    exit 1
fi

# Lizenzen der mitgelieferten Pakete neu sammeln (THIRD_PARTY_LICENSES-linux.txt, wird mit eingepackt);
# vor den Tests, weil diese die Liste mit den installierten Paketen vergleichen
"$python" tools/third_party.py || { echo 'Lizenzliste konnte nicht erzeugt werden - es wird nichts gebaut.' >&2; exit 1; }

if [[ ${1:-} == --mit-spielstand ]]; then marker=(); else marker=(-m 'not save'); fi
"$python" -m pytest tests -q "${marker[@]}" || { echo 'Tests fehlgeschlagen - es wird nichts gebaut.' >&2; exit 1; }

# PyInstaller legt --add-data in einen Ordner; im Programm heißt die Lizenzliste wie unter Windows (about.py)
mkdir -p build/linux-notices
cp THIRD_PARTY_LICENSES-linux.txt build/linux-notices/THIRD_PARTY_LICENSES.txt

# Eingepackt werden index.html, taktik.js, suche.js und die Lizenzliste (im Programm als THIRD_PARTY_LICENSES.txt);
# dev-data.json und config.json bleiben draußen. packaging bleibt drin: qtpy braucht es beim Start.
"$python" -m PyInstaller --noconfirm --clean --onefile --windowed --name Kaderkompass \
    --collect-submodules fmsave --copy-metadata fmsave --collect-all backports.zstd \
    --hidden-import webview.platforms.qt --hidden-import qtpy \
    --exclude-module setuptools --exclude-module _distutils_hack \
    --exclude-module PyQt5 --exclude-module PyQt6 --exclude-module PySide2 --exclude-module tkinter \
    --add-data cotrainer/ui/index.html:cotrainer/ui --add-data cotrainer/ui/taktik.js:cotrainer/ui \
    --add-data cotrainer/ui/suche.js:cotrainer/ui --add-data build/linux-notices/THIRD_PARTY_LICENSES.txt:. \
    cotrainer/__main__.py

# Für das Release: Programm, Starter für das Anwendungsmenü und Lizenzen in einem Archiv
staging=$(mktemp -d)
trap 'rm -rf "$staging"' EXIT
mkdir "$staging/Kaderkompass"
cp dist/Kaderkompass LICENSE THIRD_PARTY_LICENSES-linux.txt tools/linux/install.sh "$staging/Kaderkompass/"
tar -C "$staging" -czf dist/Kaderkompass-linux-x86_64.tar.gz Kaderkompass
echo "Fertig: dist/Kaderkompass ($(du -h dist/Kaderkompass | cut -f1)), dist/Kaderkompass-linux-x86_64.tar.gz"
