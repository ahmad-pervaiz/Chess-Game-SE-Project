# Architecture

```mermaid
flowchart LR
  UI[Pygame application] --> Session[Game session]
  Session --> Rules[python-chess board]
  Session --> Clock[Monotonic chess clock]
  UI --> AI[Engine worker]
  AI --> UCI[Stockfish UCI or local fallback]
  UI --> DB[SQLite repository]
  DB --> Data[Platform user data directory]
```

`python-chess` owns all move legality and board outcomes. The UI thread owns the game session; background engine workers return proposed moves and never mutate it. Persistence stores initial FEN plus all UCI moves so repetition state can be reconstructed. Bundled assets are read-only; SQLite is stored separately in the user's application data directory.
