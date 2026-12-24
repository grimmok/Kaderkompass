"""Wo Spiel, Spielstände und Programmeinstellungen liegen – unter Windows und unter Linux.

Unter Linux läuft Football Manager 27 über Steam mit Proton. Die Spielstände liegen dann im Proton-Präfix des Spiels
(…/steamapps/compatdata/<App-ID>/pfx/drive_c/users/steamuser/Documents/Sports Interactive), das Spiel selbst unter
…/steamapps/common. Steam kann mehrere Bibliotheken haben (libraryfolders.vdf) und als Flatpak oder Snap installiert sein.
"""
import glob
import os
import re
import sys

IS_WINDOWS = sys.platform == 'win32'
SI = 'Sports Interactive'
PROTON_DOCS = os.path.join('pfx', 'drive_c', 'users', 'steamuser', 'Documents', SI)
WINDOWS_STEAM = (r'SteamLibrary\steamapps\common', r'Steam\steamapps\common',
                 r'Program Files (x86)\Steam\steamapps\common', r'Program Files\Steam\steamapps\common')
LINUX_STEAM = ('.local/share/Steam', '.steam/steam', '.steam/root', '.var/app/com.valvesoftware.Steam/.local/share/Steam',
               '.var/app/com.valvesoftware.Steam/data/Steam', 'snap/steam/common/.local/share/Steam')
VDF_PATH = re.compile(r'"path"\s+"((?:[^"\\]|\\.)*)"')


def _home():
    return os.path.expanduser('~')


def _unique_dirs(paths):
    """Vorhandene Ordner, jeder nur einmal (Steam verlinkt ~/.steam/steam auf ~/.local/share/Steam)."""
    seen, out = set(), []
    for p in paths:
        if not p or not os.path.isdir(p):
            continue
        key = os.path.realpath(p)
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def config_dir():
    """Grundordner der Programmeinstellungen: %APPDATA% unter Windows, $XDG_CONFIG_HOME bzw. ~/.config unter Linux."""
    if IS_WINDOWS:
        return os.environ.get('APPDATA') or os.path.join(_home(), 'AppData', 'Roaming')
    return os.environ.get('XDG_CONFIG_HOME') or os.path.join(_home(), '.config')


def library_folders(steam_root):
    """Bibliotheken aus steamapps/libraryfolders.vdf eines Steam-Ordners, dazu der Steam-Ordner selbst."""
    found = [steam_root]
    try:
        with open(os.path.join(steam_root, 'steamapps', 'libraryfolders.vdf'), encoding='utf-8', errors='replace') as f:
            text = f.read()
    except OSError:
        return found
    found += [m.group(1).replace('\\\\', '\\') for m in VDF_PATH.finditer(text)]
    return found


def steam_libraries():
    """Steam-Bibliotheken unter Linux (Ordner, die steamapps enthalten). Unter Windows leer."""
    if IS_WINDOWS:
        return []
    libs = []
    for root in _unique_dirs(os.path.join(_home(), sub) for sub in LINUX_STEAM):
        libs += library_folders(root)
    return [lib for lib in _unique_dirs(libs) if os.path.isdir(os.path.join(lib, 'steamapps'))]


def steam_common_dirs():
    """Ordner steamapps/common, in denen die Spielinstallation liegen kann."""
    if IS_WINDOWS:
        return [f'{drv}:\\{sub}' for drv in 'CDEFGHIJ' for sub in WINDOWS_STEAM]
    return _unique_dirs(os.path.join(lib, 'steamapps', 'common') for lib in steam_libraries())


def documents_dirs():
    """Ordner „Sports Interactive“, unter denen „Football Manager …/games“ und „…/schedules“ liegen können.
    Unter Linux zuerst die Proton-Präfixe aller Steam-Bibliotheken, dann eine native Installation."""
    home = _home()
    if IS_WINDOWS:
        return [os.path.join(home, 'Documents', SI)]
    found = []
    for lib in steam_libraries():
        found += sorted(glob.glob(os.path.join(lib, 'steamapps', 'compatdata', '*', PROTON_DOCS)))
    found += [os.path.join(home, '.local', 'share', SI), os.path.join(home, 'Documents', SI)]
    return _unique_dirs(found)
