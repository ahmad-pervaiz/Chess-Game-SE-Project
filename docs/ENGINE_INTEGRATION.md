# Engine integration

`src/engine.py` finds Stockfish in PATH or common Linux locations. One worker thread requests a move from a copy of the board using python-chess UCI. The reply carries session and position IDs; the UI applies it only when both match. Missing or failed Stockfish falls back to a legal local move. UCI `Skill Level`, `Threads`, and `Hash` are configured only if the engine advertises them; skill values are clamped to its option range. No real Stockfish binary was available for integration testing.
