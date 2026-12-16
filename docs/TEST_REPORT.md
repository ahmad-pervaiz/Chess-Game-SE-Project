# Test report — 2026-12-16

Environment: Ubuntu Linux kernel 7.0.0-44-generic, Python 3.14.6, pygame-ce 2.5.8, chess 1.11.2, pytest 9.1.1.

Command: `.venv/bin/python -m pytest -q`

The final expanded run passed 15 tests. `test_rejected_moves_preserve_state_100_iterations` executed 100 rejected null-move attempts, with valid legal moves inserted every tenth iteration where the position remained active. It checked FEN, side to move, move history, castling rights, en passant, move counters, and clock snapshot. All 100 iterations passed (0% observed failure rate). The original D6 procedure was unavailable, so this is an expanded test based on the user-provided brief.

The desktop was rendered with SDL dummy video/audio drivers, including Home, Play, and Game screens. The PyInstaller one-directory Linux executable built successfully and remained running for a two-second headless smoke check from `/tmp`; it was then terminated cleanly. The user-level installer was run with temporary XDG paths. These checks do not verify visual quality. Stockfish integration was not executed because no Stockfish binary was found.

A headless render loop drew 100 Game frames with a mean draw time of 2.12 ms on the development computer. This excludes event processing, display presentation, and real GPU behavior; it is not a measured 60 FPS guarantee. Actual Home and Game screenshots are saved as `docs/home.png` and `docs/game.png`.
