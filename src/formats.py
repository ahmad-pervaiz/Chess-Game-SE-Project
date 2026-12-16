"""Safe PGN and FEN import/export helpers."""

import io
import chess
import chess.pgn
from .game import ChessGame


def export_pgn(game: ChessGame, white: str = "White", black: str = "Black") -> str:
    record = chess.pgn.Game.from_board(game.board)
    record.headers["White"] = white
    record.headers["Black"] = black
    record.headers["Result"] = game.result or "*"
    return str(record) + "\n"


def import_pgn(text: str) -> ChessGame:
    if len(text) > 2_000_000:
        raise ValueError("PGN file is too large")
    record = chess.pgn.read_game(io.StringIO(text))
    if record is None or record.errors or (not text.lstrip().startswith("[") and not list(record.mainline_moves())):
        raise ValueError("Invalid PGN")
    board = record.board()
    game = ChessGame(board.fen())
    for move in record.mainline_moves():
        if not game.make_move(move.from_square, move.to_square, move.promotion):
            raise ValueError("PGN contains an illegal move")
    return game


def import_fen(text: str) -> chess.Board:
    try:
        board = chess.Board(text.strip())
    except ValueError as error:
        raise ValueError("Invalid FEN syntax") from error
    if not board.is_valid():
        raise ValueError("FEN describes an invalid chess position")
    return board
