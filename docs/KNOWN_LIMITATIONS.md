# Known limitations

This is an expanded prototype, not yet the complete product described in the development brief.

- The dashboard, game setup, live game, and match history are implemented. Home shows actual result counts. Academy, puzzles, openings, analysis, editor, player statistics, profiles, themes, sound, PGN/FEN import UI, and achievements are not implemented.
- The game UI supports click-to-move, promotion choice, Computer vs Computer pause/stop, and PGN export to the user data directory. It lacks drag-and-drop, undo/redo controls, draw offers, captured-piece display, manual save management, and confirmation dialogs.
- Stockfish is absent in the inspected environment. UCI integration is implemented but has not been exercised against a real Stockfish binary. The fallback makes legal moves; its levels are heuristic and have no verified Elo strength.
- Five clock presets and unlimited play are available. Custom times and all requested presets are not yet available.
- The existing piece PNGs have no documented source or license. Do not redistribute them publicly until provenance is established.
- A Linux PyInstaller one-directory executable was built and passed a two-second headless launch smoke check. The packaged UI was not visually inspected. A Windows executable has not been built; Windows compatibility has not been verified.
- D1–D6 deliverables are absent, so original IDs, procedures, and integration commitments cannot be checked.
