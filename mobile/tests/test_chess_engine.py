"""Smoke tests for the mobile app's chess engine wrapper.

The engine is a thin wrapper around python-chess, so these tests focus
on the points where the wrapper adds behaviour (promotion detection,
captured-piece accounting, draw semantics, undo).
"""

import chess
import pytest

from chess_engine import ChessGame


def _play(game: ChessGame, sans):
    for san in sans:
        move = game.board.parse_san(san)
        assert game.make_move(move.from_square, move.to_square, move.promotion), san


def test_starting_position_has_white_to_move():
    g = ChessGame()
    assert g.turn == chess.WHITE
    assert "White to move" in g.status_message
    assert not g.is_game_over


def test_fools_mate_is_detected_as_checkmate():
    g = ChessGame()
    _play(g, ["f3", "e5", "g4", "Qh4"])
    assert g.board.is_checkmate()
    assert g.is_game_over
    assert "Checkmate" in g.status_message
    assert g.status_message.endswith("Black wins.")


def test_stalemate_is_detected_as_draw():
    # Classic K+Q stalemate: black king a8 is not in check but has no
    # legal move (a7 and b8 attacked by queen, b7 attacked by both).
    g = ChessGame("k7/2Q5/1K6/8/8/8/8/8 b - - 0 1")
    assert g.board.is_stalemate()
    assert g.is_game_over
    assert "stalemate" in g.status_message.lower()


def test_castling_kingside():
    g = ChessGame("r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1")
    assert g.make_move(chess.E1, chess.G1)
    rook = g.board.piece_at(chess.F1)
    king = g.board.piece_at(chess.G1)
    assert rook is not None and rook.piece_type == chess.ROOK
    assert king is not None and king.piece_type == chess.KING


def test_en_passant():
    g = ChessGame()
    _play(g, ["e4", "a6", "e5", "d5"])
    assert g.make_move(chess.E5, chess.D6)  # en passant
    assert g.board.piece_at(chess.D5) is None  # captured pawn gone
    assert g.board.piece_at(chess.D6).piece_type == chess.PAWN


def test_promotion_is_flagged_and_defaults_to_queen():
    g = ChessGame("8/P7/8/8/8/8/8/k6K w - - 0 1")
    assert g.needs_promotion(chess.A7, chess.A8)
    assert g.make_move(chess.A7, chess.A8, promotion=chess.QUEEN)
    assert g.board.piece_at(chess.A8).piece_type == chess.QUEEN


def test_promotion_auto_queen_when_not_specified():
    g = ChessGame("8/P7/8/8/8/8/8/k6K w - - 0 1")
    assert g.make_move(chess.A7, chess.A8)  # no promotion arg
    assert g.board.piece_at(chess.A8).piece_type == chess.QUEEN


def test_illegal_move_is_rejected():
    g = ChessGame()
    # Knight on b1 cannot jump to b3 (that's not its move shape).
    assert not g.make_move(chess.B1, chess.B3)


def test_resign_ends_game_for_opponent():
    g = ChessGame()
    assert g.resign(chess.WHITE)
    assert g.is_game_over
    assert g.result == "0-1"
    assert g.termination == "RESIGNATION"


def test_undo_reverses_last_move_and_updates_history():
    g = ChessGame()
    _play(g, ["e4"])
    assert g.move_history != []
    assert g.undo()
    assert g.move_history == []
    assert g.last_move is None


def test_captured_pieces_count_missing_material():
    g = ChessGame()
    # 1.e4 e5 2.Nf3 Nc6 3.Bb5 a6 4.Bxc6 — white captures a knight.
    _play(g, ["e4", "e5", "Nf3", "Nc6", "Bb5", "a6", "Bxc6"])
    captured = g.captured_pieces()
    # Exactly one black knight captured.
    black_knights = [
        p for p in captured
        if p.color == chess.BLACK and p.piece_type == chess.KNIGHT
    ]
    assert len(black_knights) == 1


def test_san_history_is_stable_under_undo():
    g = ChessGame()
    _play(g, ["e4", "e5", "Nf3"])
    assert g.san_history() == ["e4", "e5", "Nf3"]
    g.undo()
    assert g.san_history() == ["e4", "e5"]
