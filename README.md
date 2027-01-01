# ChessGame

[![Android APK](https://github.com/ahmad-pervaiz/Chess-Game-SE-Project/actions/workflows/android.yml/badge.svg)](https://github.com/ahmad-pervaiz/Chess-Game-SE-Project/actions/workflows/android.yml)
[![Tests](https://github.com/ahmad-pervaiz/Chess-Game-SE-Project/actions/workflows/tests.yml/badge.svg)](https://github.com/ahmad-pervaiz/Chess-Game-SE-Project/actions/workflows/tests.yml)
[![Latest release](https://img.shields.io/github/v/release/ahmad-pervaiz/Chess-Game-SE-Project?label=APK&color=0b6)](https://github.com/ahmad-pervaiz/Chess-Game-SE-Project/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An offline Pygame desktop chess application built with python-chess, now
shipping alongside an Android/Kivy build that reuses the same rule
engine. The project began as a small local chess prototype for the Fall
2026 Software Engineering course. It now has a resizable dashboard,
game setup, local and computer play, clocks, saves, and match history.
The broader product brief remains in progress; [known
limitations](docs/KNOWN_LIMITATIONS.md) lists unfinished features.

## Current features

Actual application captures (Pygame dummy display, 1280×800):

![Home dashboard](docs/home.png)
![Live game](docs/game.png)

- Legal chess moves, checkmate, stalemate, automatic draws, and explicit claims for threefold repetition and the fifty-move rule via python-chess.
- Human vs Human, Human vs Computer, Computer vs Computer, and practice game modes.
- Seven heuristic computer difficulty categories. Stockfish is used through UCI when available; otherwise a local legal-move fallback plays.
- Unlimited or preset Fischer clocks, promotion choice, move history in SAN, board flipping, resignation, draw claims, autosave, resume, and completed match history.
- SQLite storage in the user's data directory. PGN and FEN import/export helper APIs are included, though there is no UI for them yet.

## Technology and architecture

Python 3, pygame-ce, python-chess, SQLite, pytest, and PyInstaller. The Pygame application owns a `GameSession`, which coordinates `ChessGame` and `ChessClock`. A background `EngineWorker` proposes moves tagged with session and position IDs. `Storage` persists JSON session snapshots and PGN records. See [architecture](docs/ARCHITECTURE.md).

## Run from source

Python 3.10 or newer is required. On Ubuntu, create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m src.main
```

On Windows, use `py -m venv .venv`, `.venv\\Scripts\\python -m pip install -r requirements.txt`, then `.venv\\Scripts\\python -m src.main`. Windows source execution has not been verified in this development environment.

Stockfish is optional. On Ubuntu, install it with `sudo apt install stockfish` if desired; the application never runs this command automatically. Without Stockfish, the fallback opponent remains available. The UI currently has no custom engine path setting.

## Play

From Home, choose Play Computer or Local Multiplayer, cycle the game options, and start. Click a piece and a legal destination. Promotion opens a choice dialog. `Esc` clears selection; `F11` toggles fullscreen. During play, use Save, Flip, Claim draw, or Resign. Resume last game appears on Home when an unfinished saved session exists. Completed results appear in History. Computer vs Computer is available from the mode selector.

The SQLite file is at `$XDG_DATA_HOME/chessgame/chessgame.sqlite3` on Linux, or `~/.local/share/chessgame/chessgame.sqlite3` when `XDG_DATA_HOME` is unset. On Windows it is at `%APPDATA%\\ChessGame\\chessgame.sqlite3`.

## Tests

```bash
.venv/bin/python -m pytest -q
```

The original `.venv/bin/pytest` launcher in this checkout points to an old directory; invoking pytest as a module avoids that stale path.

## Android build (APK)

An Android/Kivy variant of the game lives under [`mobile/`](mobile/). It
reuses `python-chess` for full rule enforcement and is packaged with
Buildozer.

**Download the latest APK** (no build needed):
[Release v1.1.0](https://github.com/ahmad-pervaiz/Chess-Game-SE-Project/releases/tag/v1.1.0)
ships a universal debug APK supporting `arm64-v8a` and `armeabi-v7a`.

To install on an Android phone:
1. Open the release link in the phone's browser.
2. Download `chessgame-1.0-arm64-v8a_armeabi-v7a-debug.apk`.
3. Tap the file to install — allow "install from unknown sources" on
   the first install.
4. Launch **Chess Game** from the app drawer.

To build the APK yourself:

```bash
cd mobile
buildozer -v android debug
# -> mobile/bin/chessgame-1.0-arm64-v8a_armeabi-v7a-debug.apk
```

See [mobile/README.md](mobile/README.md) for prerequisites, UI details and
how to run the same app on desktop (`python mobile/main.py`) during
development.

## Linux standalone build

```bash
.venv/bin/python -m pip install pyinstaller
.venv/bin/python -m PyInstaller --noconfirm packaging/chessgame.spec
dist/ChessGame/ChessGame
bash scripts/install-user.sh
```

`install-user.sh` installs into the current user's data directory and writes a desktop entry. `bash scripts/uninstall-user.sh` removes the installed application while preserving game data. A Windows executable must be built on Windows; PyInstaller is not a cross-compiler. See [packaging guide](docs/PACKAGING_GUIDE.md).

## Troubleshooting and limitations

If the computer opponent reports Stockfish unavailable, it will use the local fallback. If graphics initialization fails, check the display environment; automated smoke tests use `SDL_VIDEODRIVER=dummy`. If a saved game cannot load, the application reports the error and keeps the database in place. The source piece images have no recorded license, so public redistribution requires resolving their provenance. Read [known limitations](docs/KNOWN_LIMITATIONS.md) before treating this as a complete product.

## Documentation

[Project analysis](docs/PROJECT_ANALYSIS.md) · [Implementation plan](docs/IMPLEMENTATION_PLAN.md) · [Requirements traceability](docs/REQUIREMENTS_TRACEABILITY.md) · [Database design](docs/DATABASE_DESIGN.md) · [Engine integration](docs/ENGINE_INTEGRATION.md) · [Test report](docs/TEST_REPORT.md)

## License

Released under the MIT License — see [`LICENSE`](LICENSE). Dependency
and piece-image asset licences still need to be reviewed before
redistributing the piece PNGs on their own.
