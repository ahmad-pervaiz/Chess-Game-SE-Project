# User guide

Launch with `.venv/bin/python -m src.main` or the packaged `ChessGame` executable. Choose a match from Home, cycle the setup options, and select Start game. Click a piece, then a highlighted legal destination. A pawn reaching the last rank opens the promotion choice. Save stores the active game; Resume last game appears on Home. Claim draw works only when a threefold or fifty-move claim is available. Resign ends the current match. Completed games appear in History. `Esc` clears a selection and `F11` toggles fullscreen.

Export PGN writes a file named after the session ID in the `exports` subdirectory of the user data location. Computer vs Computer shows Pause/Resume and Stop controls. Stop returns to Home and preserves the game for later resumption.
