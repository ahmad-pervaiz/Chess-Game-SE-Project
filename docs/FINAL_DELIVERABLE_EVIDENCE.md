# Deliverable evidence — 2026-12-16

- Baseline: clean prototype with seven tests and no D1–D6 files.
- Automated result: 15 tests passed; the 100-iteration expanded NFR-02 test passed all iterations.
- UI: Home, Play, and Game rendered in dummy SDL smoke test.
- Packaging: PyInstaller 6.22.3 built `dist/ChessGame/ChessGame`; the bundle stayed running during a two-second headless test from `/tmp` and exited cleanly on termination. A temporary user-level installation succeeded.
- Performance: 100 dummy-driver Game frames averaged 2.12 ms per draw. This does not include full event loop or real display presentation.
- Screenshots: `docs/home.png` and `docs/game.png` were captured from implemented Pygame screens.
- Unverified: real Stockfish play, manual visual behavior, Windows build, and the deferred modules in `KNOWN_LIMITATIONS.md`.
