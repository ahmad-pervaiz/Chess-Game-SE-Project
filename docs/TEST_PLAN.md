# Test plan

Automated core tests cover standard moves, turn order, checkmate, restart, clock switching, save/restore with repetition, fallback legality, and 100 rejected-move state integrity iterations. Run with `.venv/bin/python -m pytest -q`. Separate manual checks are needed for layout at 900×650, 1280×800, and 1366×768, promotion modal, color/orientation, fullscreen, Stockfish behavior, and packaged launch. These manual checks are not recorded as passed.
