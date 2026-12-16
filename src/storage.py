"""Small SQLite repository for profiles, sessions, and completed games."""

import json
import os
import sqlite3
from pathlib import Path
import chess.pgn
from .session import GameSession


def data_directory() -> Path:
    if os.name == "nt":
        return Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "ChessGame"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "chessgame"


class Storage:
    def __init__(self, path: Path | None = None):
        self.path = path or data_directory() / "chessgame.sqlite3"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA journal_mode = WAL")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY, player_id INTEGER REFERENCES players(id) ON DELETE SET NULL,
                label TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS games (
                id TEXT PRIMARY KEY, player_id INTEGER REFERENCES players(id) ON DELETE SET NULL,
                mode TEXT NOT NULL, result TEXT NOT NULL, termination TEXT NOT NULL,
                pgn TEXT NOT NULL, completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            PRAGMA user_version = 1;
        """)
        self.db.commit()

    def create_player(self, name: str) -> int:
        name = name.strip()
        if not 1 <= len(name) <= 40:
            raise ValueError("Name must contain 1 to 40 characters")
        with self.db:
            return self.db.execute("INSERT INTO players(name) VALUES (?)", (name,)).lastrowid

    def players(self) -> list[dict]:
        return [dict(row) for row in self.db.execute("SELECT * FROM players ORDER BY id")]

    def save_session(self, session: GameSession, player_id: int | None = None, label: str = "Autosave"):
        payload = json.dumps(session.serialize())
        with self.db:
            self.db.execute("""INSERT INTO sessions(id, player_id, label, payload) VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET label=excluded.label, payload=excluded.payload,
                updated_at=CURRENT_TIMESTAMP""", (session.id, player_id, label, payload))

    def load_session(self, session_id: str) -> GameSession:
        row = self.db.execute("SELECT payload FROM sessions WHERE id=?", (session_id,)).fetchone()
        if row is None:
            raise KeyError(session_id)
        return GameSession.restore(json.loads(row["payload"]))

    def latest_session_id(self) -> str | None:
        row = self.db.execute("SELECT id FROM sessions ORDER BY updated_at DESC, rowid DESC LIMIT 1").fetchone()
        return row["id"] if row else None

    def record_completed(self, session: GameSession, player_id: int | None = None):
        if not session.game.is_game_over or session.game.result is None:
            raise ValueError("Only completed games may be recorded")
        pgn = chess.pgn.Game.from_board(session.game.board)
        pgn.headers["Event"] = "ChessGame local match"
        pgn.headers["White"] = session.config.white_name
        pgn.headers["Black"] = session.config.black_name
        pgn.headers["Result"] = session.game.result
        with self.db:
            self.db.execute("""INSERT OR IGNORE INTO games(id, player_id, mode, result, termination, pgn)
                VALUES (?, ?, ?, ?, ?, ?)""", (session.id, player_id, session.config.mode,
                session.game.result, session.game.termination or "UNKNOWN", str(pgn)))
            self.db.execute("DELETE FROM sessions WHERE id=?", (session.id,))

    def recent_games(self, limit: int = 10) -> list[dict]:
        return [dict(row) for row in self.db.execute(
            "SELECT id, mode, result, termination, completed_at FROM games ORDER BY completed_at DESC LIMIT ?", (limit,))]

    def result_counts(self) -> dict[str, int]:
        counts = {"1-0": 0, "0-1": 0, "1/2-1/2": 0}
        for row in self.db.execute("SELECT result, COUNT(*) AS total FROM games GROUP BY result"):
            if row["result"] in counts:
                counts[row["result"]] = row["total"]
        return counts

    def close(self):
        self.db.close()
