#!/usr/bin/env bash
# Richtet Kaderkompass für den eigenen Benutzer ein: Programm nach ~/.local/bin, Eintrag im Anwendungsmenü.
# Aufruf im entpackten Ordner: ./install.sh        Entfernen: ./install.sh --entfernen
set -euo pipefail
cd "$(dirname "$0")"
bin="${XDG_BIN_HOME:-$HOME/.local/bin}"
apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
desktop="$apps/kaderkompass.desktop"

if [[ ${1:-} == --entfernen ]]; then
    rm -f "$bin/Kaderkompass" "$desktop"
    echo "Kaderkompass entfernt. Die Einstellungen liegen weiter in ${XDG_CONFIG_HOME:-$HOME/.config}/Kaderkompass."
    exit 0
fi

mkdir -p "$bin" "$apps"
install -m 755 Kaderkompass "$bin/Kaderkompass"
cat > "$desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Kaderkompass
Comment=Analysiert Spielstände von Football Manager 27: Kader, Transfers, Taktik und Training
Exec="$bin/Kaderkompass"
Icon=applications-games
Terminal=false
Categories=Game;Utility;
DESKTOP
command -v update-desktop-database >/dev/null && update-desktop-database "$apps" 2>/dev/null || true
echo "Kaderkompass ist eingerichtet: im Anwendungsmenü oder mit $bin/Kaderkompass starten."
