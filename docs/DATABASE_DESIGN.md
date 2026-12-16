# Database design

SQLite is created at `$XDG_DATA_HOME/chessgame/chessgame.sqlite3` or `~/.local/share/chessgame/chessgame.sqlite3` on Linux, and `%APPDATA%/ChessGame/chessgame.sqlite3` on Windows. Foreign keys and WAL are enabled. `PRAGMA user_version` is 1.

```mermaid
erDiagram
  players ||--o{ sessions : owns
  players ||--o{ games : owns
  players { int id PK string name string created_at }
  sessions { string id PK int player_id FK string label string payload string updated_at }
  games { string id PK int player_id FK string mode string result string termination string pgn string completed_at }
```

Session payload is JSON containing the initial FEN and complete UCI move sequence, configuration, result, and clock state. The board is reconstructed by replaying moves, preserving repetition history. Completed games are inserted with `INSERT OR IGNORE` by session ID to prevent duplicate records. More detailed normalized move, training, and settings tables remain future work.
