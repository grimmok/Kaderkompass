"""Orte von Spiel und Spielständen unter Linux (Steam mit Proton, mehrere Bibliotheken, Flatpak)."""
import os
import sys

import pytest

from cotrainer import api, extract, paths, plans, saves

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="Linux-Pfade")
PROTON = ("pfx", "drive_c", "users", "steamuser", "Documents", "Sports Interactive")


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(os.path, "expanduser", lambda p: str(tmp_path) if p == "~" else p)
    return tmp_path


def _steam(root, libraries=()):
    (root / "steamapps").mkdir(parents=True)
    entries = "".join(f'\t"{k}"\n\t{{\n\t\t"path"\t\t"{lib}"\n\t}}\n' for k, lib in enumerate([root, *libraries]))
    (root / "steamapps" / "libraryfolders.vdf").write_text(f'"libraryfolders"\n{{\n{entries}}}\n', encoding="utf-8")
    for lib in libraries:
        (lib / "steamapps").mkdir(parents=True, exist_ok=True)
    return root


def _proton_games(lib, appid, game="Football Manager 27", save=None, mtime=0):
    d = lib.joinpath("steamapps", "compatdata", str(appid), *PROTON, game, "games")
    d.mkdir(parents=True)
    if save:
        (d / save).write_bytes(b"x")
        os.utime(d / save, (mtime, mtime))
    return d


def test_libraries_from_libraryfolders_vdf(home, tmp_path):
    extra = tmp_path / "platte" / "SteamLibrary"
    root = _steam(home / ".local" / "share" / "Steam", [extra])
    (home / ".steam").mkdir(); os.symlink(root, home / ".steam" / "steam")          # wie bei Steam: Verweis
    assert paths.steam_libraries() == [str(root), str(extra)]
    assert paths.steam_common_dirs() == []                                            # noch kein Spiel installiert


def test_flatpak_steam_is_found(home):
    root = _steam(home / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam")
    assert paths.steam_libraries() == [str(root)]


def test_default_saves_dir_in_proton_prefix_with_newest_save(home, tmp_path):
    extra = tmp_path / "platte"
    root = _steam(home / ".local" / "share" / "Steam", [extra])
    _proton_games(root, 3551340, "Football Manager 26", "alt.fm", 1_000_000)
    new = _proton_games(extra, 4530370, "Football Manager 27", "neu.fm", 2_000_000)
    _proton_games(root, 4530370, "Football Manager 27")                                # ohne Spielstand
    assert saves.default_saves_dir() == str(new)


def test_native_linux_folder_counts_too(home):
    d = home / ".local" / "share" / "Sports Interactive" / "Football Manager 27" / "games"; d.mkdir(parents=True)
    (d / "a.fm").write_bytes(b"x")
    assert saves.default_saves_dir() == str(d)


def test_lang_db_in_steam_library(home, tmp_path):
    extra = tmp_path / "platte"
    _steam(home / ".local" / "share" / "Steam", [extra])
    db = extra.joinpath("steamapps", "common", "Football Manager 27", "shared", "data", "database", "db", "2700", "2700_fm")
    db.mkdir(parents=True); (db / "lang_db.dat").write_bytes(b"x")
    assert extract.find_lang_db({}) == str(db / "lang_db.dat")
    assert api._lang_db_in(str(extra / "steamapps" / "common" / "Football Manager 27")) == str(db / "lang_db.dat")


def test_schedules_next_to_proton_saves(home):
    games = _proton_games(_steam(home / ".local" / "share" / "Steam"), 4530370, save="a.fm")
    assert plans.schedules_dir(str(games)) == str(games.parent / "schedules")
    assert plans.schedules_dir(None) == str(games.parent / "schedules")              # angelegt, also gefunden


def test_config_dir_follows_xdg(monkeypatch, home):
    monkeypatch.setenv("XDG_CONFIG_HOME", "/x/konfig")
    assert paths.config_dir() == "/x/konfig"
    monkeypatch.delenv("XDG_CONFIG_HOME")
    assert paths.config_dir() == str(home / ".config")
