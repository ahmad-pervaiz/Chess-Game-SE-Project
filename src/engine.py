"""Asynchronous UCI opponent with legal local fallback."""

import random
import shutil
from concurrent.futures import ThreadPoolExecutor, Future
from dataclasses import dataclass
from pathlib import Path
import chess
import chess.engine


LEVELS = {
    "Beginner": (1, 0.03), "Novice": (2, 0.05), "Intermediate": (4, 0.08),
    "Advanced": (7, 0.15), "Expert": (11, 0.3), "Master": (16, 0.5),
    "Grandmaster": (22, 1.0),
}


def find_stockfish(configured: str | None = None) -> str | None:
    candidates = [configured, shutil.which("stockfish"), "/usr/games/stockfish", "/usr/bin/stockfish"]
    for candidate in candidates:
        if candidate and Path(candidate).is_file() and Path(candidate).stat().st_mode & 0o111:
            return str(candidate)
    return None


def fallback_move(board: chess.Board, rng: random.Random | None = None,
                  level: str = "Beginner") -> chess.Move | None:
    rng = rng or random.Random()
    moves = list(board.legal_moves)
    if not moves:
        return None
    if level not in LEVELS:
        raise ValueError("Unknown difficulty")
    values = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3,
              chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
    scored = []
    for move in moves:
        victim = board.piece_at(move.to_square)
        if board.is_en_passant(move):
            gain = 1
        else:
            gain = values[victim.piece_type] if victim else 0
        gain += values.get(move.promotion, 0) - 1 if move.promotion else 0
        board.push(move)
        if board.is_checkmate():
            gain += 100
        elif board.is_check():
            gain += 0.3
        if level in ("Advanced", "Expert", "Master", "Grandmaster") and not board.is_game_over():
            replies = list(board.legal_moves)
            worst = max((values[board.piece_at(r.to_square).piece_type]
                         if board.piece_at(r.to_square) else 0) for r in replies) if replies else 0
            gain -= worst * 0.7
        board.pop()
        scored.append((gain, rng.random(), move))
    scored.sort(reverse=True)
    # Stronger profiles select from fewer of the best scored moves.
    choices = {"Beginner": len(scored), "Novice": max(1, len(scored) // 2),
               "Intermediate": max(1, len(scored) // 4), "Advanced": 4,
               "Expert": 3, "Master": 2, "Grandmaster": 1}
    return rng.choice(scored[:min(len(scored), choices[level])])[2]


@dataclass
class EngineReply:
    session_id: str
    position_id: int
    move: chess.Move | None
    source: str
    error: str | None = None


def calculate(board: chess.Board, level: str, path: str | None, session_id: str,
              position_id: int, seed: int | None = None) -> EngineReply:
    if level not in LEVELS:
        raise ValueError("Unknown difficulty")
    if board.is_game_over(claim_draw=False):
        return EngineReply(session_id, position_id, None, "none")
    error = None
    if path:
        engine = None
        try:
            engine = chess.engine.SimpleEngine.popen_uci(path, timeout=5)
            options = engine.options
            if "Threads" in options:
                engine.configure({"Threads": 1})
            if "Hash" in options:
                engine.configure({"Hash": 16})
            if "Skill Level" in options:
                option = options["Skill Level"]
                skill = max(option.min or 0, min(option.max or 20, LEVELS[level][0]))
                engine.configure({"Skill Level": skill})
            result = engine.play(board, chess.engine.Limit(time=LEVELS[level][1]))
            if result.move in board.legal_moves:
                return EngineReply(session_id, position_id, result.move, "stockfish")
            error = "Engine returned an illegal move"
        except (OSError, chess.engine.EngineError, chess.engine.EngineTerminatedError, TimeoutError) as exc:
            error = str(exc)
        finally:
            if engine:
                try:
                    engine.quit()
                except (OSError, chess.engine.EngineError):
                    pass
    return EngineReply(session_id, position_id, fallback_move(board, random.Random(seed), level), "fallback", error)


class EngineWorker:
    def __init__(self, path: str | None = None):
        self.path = find_stockfish(path)
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="chess-engine")
        self.pending: Future | None = None

    def request(self, board: chess.Board, level: str, session_id: str, position_id: int) -> bool:
        if self.pending and not self.pending.done():
            return False
        self.pending = self.pool.submit(calculate, board.copy(stack=True), level, self.path,
                                        session_id, position_id)
        return True

    def poll(self) -> EngineReply | None:
        if self.pending and self.pending.done():
            future, self.pending = self.pending, None
            return future.result()
        return None

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
