"""Game plus clock; only this object accepts player and engine moves."""

from dataclasses import dataclass, asdict
from uuid import uuid4
import chess
from .game import ChessGame
from .chess_clock import ChessClock


@dataclass
class GameConfig:
    mode: str = "human"
    difficulty: str = "Intermediate"
    human_color: bool = chess.WHITE
    minutes: float | None = None
    increment: float = 0
    white_name: str = "White"
    black_name: str = "Black"

    def __post_init__(self):
        if self.mode not in {"human", "computer", "auto", "practice"}:
            raise ValueError("Unknown game mode")
        if self.minutes is not None and self.minutes <= 0:
            raise ValueError("Initial time must be positive")
        if self.increment < 0:
            raise ValueError("Increment must be nonnegative")


class GameSession:
    def __init__(self, config: GameConfig | None = None, fen: str | None = None,
                 now=None):
        self.id = uuid4().hex
        self.config = config or GameConfig()
        self.game = ChessGame(fen)
        kwargs = {"now": now} if now is not None else {}
        self.clock = ChessClock(None if self.config.minutes is None else self.config.minutes * 60,
                                self.config.increment, **kwargs)
        self.clock.start(self.game.turn)
        self.position_id = 0

    def move(self, move: chess.Move) -> bool:
        if self.clock.expired() is not None:
            self.game.timeout(self.clock.expired())
            self.clock.pause()
            return False
        color = self.game.turn
        if not self.game.make_move(move.from_square, move.to_square, move.promotion):
            return False
        self.position_id += 1
        if self.game.is_game_over:
            self.clock.pause()
        else:
            self.clock.move_completed(color)
        return True

    def tick(self):
        expired = self.clock.expired()
        if expired is not None and self.game.timeout(expired):
            self.clock.pause()
            return True
        return False

    def serialize(self) -> dict:
        return {"id": self.id, "config": asdict(self.config), "initial_fen": self.game.initial_fen,
                "moves": [m.uci() for m in self.game.move_history], "result": self.game.result,
                "termination": self.game.termination, "clock": self.clock.snapshot()}

    @classmethod
    def restore(cls, data: dict, now=None):
        session = cls(GameConfig(**data["config"]), data["initial_fen"], now)
        for uci in data["moves"]:
            move = chess.Move.from_uci(uci)
            if not session.game.make_move(move.from_square, move.to_square, move.promotion):
                raise ValueError("Saved session contains illegal move")
        session.id = data["id"]
        session.position_id = len(data["moves"])
        session.game.result = data["result"]
        session.game.termination = data["termination"]
        session.game._update_status()
        kwargs = {"now": now} if now is not None else {}
        session.clock = ChessClock.restore(data["clock"], **kwargs)
        return session
