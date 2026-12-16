"""Independent Fischer clock using monotonic elapsed time."""

import time
from typing import Callable, Optional
import chess


class ChessClock:
    def __init__(self, initial_seconds: Optional[float], increment_seconds: float = 0,
                 now: Callable[[], float] = time.monotonic):
        if initial_seconds is not None and initial_seconds <= 0:
            raise ValueError("Initial time must be positive")
        if increment_seconds < 0:
            raise ValueError("Increment must be nonnegative")
        self.initial_seconds = initial_seconds
        self.increment_seconds = increment_seconds
        self.now = now
        self.remaining = {chess.WHITE: initial_seconds, chess.BLACK: initial_seconds}
        self.active: Optional[chess.Color] = None
        self.started_at: Optional[float] = None

    def start(self, color: chess.Color) -> None:
        if self.active is not None:
            raise RuntimeError("Clock already running")
        self.active = color
        self.started_at = self.now()

    def left(self, color: chess.Color) -> Optional[float]:
        value = self.remaining[color]
        if value is None:
            return None
        if self.active == color:
            return max(0.0, value - (self.now() - self.started_at))
        return max(0.0, value)

    def expired(self) -> Optional[chess.Color]:
        if self.active is not None and self.left(self.active) == 0:
            return self.active
        return None

    def move_completed(self, color: chess.Color) -> None:
        if self.active != color:
            raise RuntimeError("Move and active clock disagree")
        left = self.left(color)
        self.remaining[color] = None if left is None else left + self.increment_seconds
        self.active = not color
        self.started_at = self.now()

    def pause(self) -> None:
        if self.active is not None:
            self.remaining[self.active] = self.left(self.active)
            self.active = None
            self.started_at = None

    def snapshot(self) -> dict:
        return {"white": self.left(chess.WHITE), "black": self.left(chess.BLACK),
                "active": self.active, "initial": self.initial_seconds,
                "increment": self.increment_seconds}

    @classmethod
    def restore(cls, data: dict, now: Callable[[], float] = time.monotonic):
        clock = cls(data["initial"], data["increment"], now)
        clock.remaining = {chess.WHITE: data["white"], chess.BLACK: data["black"]}
        if data["active"] is not None:
            clock.start(data["active"])
        return clock
