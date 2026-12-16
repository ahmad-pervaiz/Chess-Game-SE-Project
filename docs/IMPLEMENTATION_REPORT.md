# Implementation report — 2026-12-16

## Baseline and architecture

The original checkout was a clean Pygame/python-chess prototype: fixed 640×720 board, local click-to-move play, queen-only automatic promotion, and seven tests. No D1–D6 deliverable files were present. The application now separates rules (`src/game.py`), clocks (`src/chess_clock.py`), session coordination (`src/session.py`), UCI/fallback play (`src/engine.py`), SQLite (`src/storage.py`), PGN/FEN helpers (`src/formats.py`), and Pygame presentation (`src/desktop.py`). The UI thread alone applies moves.

## Delivered behavior

Home dashboard, new-game setup, Human vs Human, Human vs Computer, Computer vs Computer, practice mode, seven heuristic difficulty categories, five clock presets plus unlimited, promotion selection, SAN move history, board flip, save/resume, resignation, draw claims, basic match history, actual result counts, PGN export button, and a local fallback computer opponent. Claimable and automatic draws are distinguished. The position is replayed from its initial FEN and complete move list when a session is restored.

## Partially implemented and deferred

Stockfish UCI integration exists but was not tested with a real engine because Stockfish was absent. The fallback levels are heuristic, not calibrated Elo. PGN/FEN import APIs exist without UI. Additional time presets and custom clocks are absent. Academy, puzzles, openings, analysis, position editor, profile management, achievements, themes, audio, detailed statistics, full settings, and Windows packaging remain deferred. See `KNOWN_LIMITATIONS.md`.

## Files

Modified: `.gitignore`, `README.md`, `requirements.txt`, `src/game.py`, `src/main.py`.

Created: `main.py`, `requirements-dev.txt`, `CHANGELOG.md`; `src/chess_clock.py`, `src/session.py`, `src/storage.py`, `src/engine.py`, `src/formats.py`, `src/desktop.py`; `tests/test_session.py`, `tests/test_formats.py`; packaging spec/desktop entry; user install/uninstall scripts; the documents and screenshots under `docs/`. The original source and assets remain in place.

## Dependencies and storage

The existing virtual environment already contained pygame-ce 2.5.8, chess 1.11.2, and pytest 9.1.1. PyInstaller 6.22.3 and its dependencies were installed into that virtual environment. No system package was installed. SQLite stores `players`, `sessions`, and `games` in the platform user data directory, defaulting to `~/.local/share/chessgame/chessgame.sqlite3` on Linux. Session payload includes the initial FEN, UCI moves, config, result, and clock snapshot; completed records include PGN. Stockfish was not found in PATH or common Ubuntu locations. The worker queries supported UCI options and clamps skill values; no Elo calibration was performed.

## Verification

`.venv/bin/python -m pytest -q`: 15 passed, one python-chess deprecation warning. The expanded NFR-02 test executed 100 rejected-move iterations with interleaved legal moves, 100 successful checks, 0 failures, 0% observed failure rate. The actual D6 file was unavailable; its original procedure could not be checked. Home, Play, and Game rendered with dummy SDL drivers. The final Linux PyInstaller one-directory bundle built and remained alive for a two-second launch smoke check from `/tmp`, then exited cleanly on termination. A temporary user-level install was run. A 100-frame dummy-driver Game draw loop averaged 2.12 ms per frame, excluding the full event loop and real display presentation. Manual visual interaction, real Stockfish, and Windows were not tested.

## Commands

```bash
.venv/bin/python -m src.main
.venv/bin/python -m pytest -q
.venv/bin/python -m PyInstaller --noconfirm packaging/chessgame.spec
dist/ChessGame/ChessGame
bash scripts/install-user.sh
bash scripts/uninstall-user.sh
```

The installer places the bundle in the user's XDG data directory and creates a desktop entry. The uninstall script removes installed application files and preserves the SQLite database. The bundle is Linux-specific; build on Windows for a Windows executable.

## Traceability and maintenance

The matrix in `REQUIREMENTS_TRACEABILITY.md` separates expanded brief IDs from the unavailable original course IDs. The immediate maintenance priorities are completing the deferred modules, adding a real Stockfish integration test, expanding clock/config options, testing the UI manually at target resolutions, resolving piece-asset license provenance, and verifying Windows builds. Do not distribute the unknown-license piece images publicly until their rights are established.
