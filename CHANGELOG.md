# Changelog

## 1.1.0 — 2027-01-01

- Added a Kivy-based Android/mobile variant of the game under `mobile/`
  that reuses `python-chess` for full rule enforcement (castling, en
  passant, promotion, check/checkmate/stalemate, insufficient material,
  50-move rule, threefold repetition).
- Added a clean touch UI: selected-square highlight, green legal-move
  dots, red capture rings, gold last-move trail, red in-check glow,
  captured-piece strips, scrollable move list, and New/Undo/Flip/Draw/
  Resign controls. Pawn promotion and game-over use modal popups.
- Added a GitHub Actions workflow that builds a debug APK on every `v*`
  tag and publishes it to a GitHub Release. Universal APK supporting
  `arm64-v8a` and `armeabi-v7a`.
- First released APK: `chessgame-1.0-arm64-v8a_armeabi-v7a-debug.apk`
  (30.6 MB), attached to Release v1.1.0.

## 0.2.0 — 2026-12-16

- Added a resizable dashboard, game setup, live match UI, and match history.
- Added Fischer clocks, session replay persistence, SQLite records, background UCI opponent, and legal fallback.
- Corrected claimable draw semantics and added explicit resignation, timeout, and draw claims.
- Added PGN/FEN helpers, 100-iteration state integrity test, documentation, and Linux PyInstaller bundle configuration.
- Built and headless-smoke-tested a Linux one-directory executable.

## 0.1.0 — initial prototype

- Added local click-to-move gameplay with python-chess and seven rule tests.
