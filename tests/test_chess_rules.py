"""
Automated unit tests for ChessGame core logic and rules enforcement.

Tests cover:
- Starting position verification (32 pieces, White turn)
- Legal move execution and board updates
- Illegal move rejection
- Alternating turns
- Selection and deselection logic
- Captures
- Check and checkmate detection
- Restart / reset behavior
"""

import pytest
import chess
from src.game import ChessGame


def test_initial_board_setup():
    """Verify that a new game has all 32 pieces in their correct initial squares."""
    game = ChessGame()

    assert game.turn == chess.WHITE
    assert not game.is_game_over
    assert game.selected_square is None
    assert game.last_move is None
    assert len(game.move_history) == 0

    # Count pieces
    piece_count = sum(1 for sq in chess.SQUARES if game.get_piece_at(sq) is not None)
    assert piece_count == 32

    # Check specific pieces
    assert game.get_piece_at(chess.E1) == chess.Piece(chess.KING, chess.WHITE)
    assert game.get_piece_at(chess.E8) == chess.Piece(chess.KING, chess.BLACK)
    assert game.get_piece_at(chess.D1) == chess.Piece(chess.QUEEN, chess.WHITE)
    assert game.get_piece_at(chess.D8) == chess.Piece(chess.QUEEN, chess.BLACK)


def test_legal_move_updates_board():
    """Verify that a legal move updates piece positions and changes the turn."""
    game = ChessGame()

    # Move e2 to e4
    success = game.make_move(chess.E2, chess.E4)
    assert success is True
    assert game.get_piece_at(chess.E2) is None
    assert game.get_piece_at(chess.E4) == chess.Piece(chess.PAWN, chess.WHITE)
    assert game.turn == chess.BLACK
    assert game.last_move == chess.Move(chess.E2, chess.E4)
    assert len(game.move_history) == 1


def test_illegal_move_rejected():
    """Verify that an illegal move is rejected and does not alter the board."""
    game = ChessGame()

    # Attempt to move white pawn backwards or through pieces
    success = game.make_move(chess.E2, chess.E5)
    assert success is False
    assert game.get_piece_at(chess.E2) == chess.Piece(chess.PAWN, chess.WHITE)
    assert game.turn == chess.WHITE

    # Attempt to move black piece on white's turn
    black_move = game.make_move(chess.E7, chess.E5)
    assert black_move is False
    assert game.turn == chess.WHITE


def test_mouse_selection_flow():
    """Test piece selection, switching selection, and executing move via select_square."""
    game = ChessGame()

    # 1. Clicking an empty square selects nothing
    assert game.select_square(chess.E4) is False
    assert game.selected_square is None

    # 2. Clicking a Black piece on White's turn does not select it
    assert game.select_square(chess.E7) is False
    assert game.selected_square is None

    # 3. Clicking a White piece selects it
    assert game.select_square(chess.E2) is True
    assert game.selected_square == chess.E2

    # 4. Clicking the same piece deselects it
    assert game.select_square(chess.E2) is True
    assert game.selected_square is None

    # 5. Clicking another friendly piece switches selection
    game.select_square(chess.E2)
    assert game.selected_square == chess.E2
    game.select_square(chess.D2)
    assert game.selected_square == chess.D2

    # 6. Clicking a legal destination square executes the move
    destinations = game.get_legal_destinations(chess.D2)
    assert chess.D4 in destinations

    success = game.select_square(chess.D4)
    assert success is True
    assert game.selected_square is None
    assert game.get_piece_at(chess.D4) == chess.Piece(chess.PAWN, chess.WHITE)
    assert game.turn == chess.BLACK


def test_capture_piece():
    """Verify capture mechanics: captured piece is replaced on target square."""
    game = ChessGame()

    # 1. e4 d5
    game.make_move(chess.E2, chess.E4)
    game.make_move(chess.D7, chess.D5)

    # 2. exd5 (White captures Black pawn)
    success = game.make_move(chess.E4, chess.D5)
    assert success is True
    assert game.get_piece_at(chess.D5) == chess.Piece(chess.PAWN, chess.WHITE)
    assert game.get_piece_at(chess.E4) is None
    assert game.turn == chess.BLACK


def test_check_and_checkmate_detection():
    """Verify check and checkmate (Fool's Mate: 1. f3 e5 2. g4 Qh4#)."""
    game = ChessGame()

    # 1. f3 e5
    game.make_move(chess.F2, chess.F3)
    game.make_move(chess.E7, chess.E5)

    # 2. g4 Qh4#
    game.make_move(chess.G2, chess.G4)
    game.make_move(chess.D8, chess.H4)

    assert game.board.is_checkmate() is True
    assert game.is_game_over is True
    assert "Checkmate" in game.status_message
    assert "Black wins" in game.status_message

    # No further moves allowed after checkmate
    assert game.make_move(chess.A2, chess.A3) is False


def test_reset_game():
    """Verify that reset restores starting state."""
    game = ChessGame()

    # Make moves
    game.make_move(chess.E2, chess.E4)
    game.make_move(chess.E7, chess.E5)
    assert len(game.move_history) == 2

    # Reset
    game.reset()
    assert game.turn == chess.WHITE
    assert len(game.move_history) == 0
    assert game.last_move is None
    assert game.selected_square is None
    assert game.get_piece_at(chess.E2) == chess.Piece(chess.PAWN, chess.WHITE)
    assert game.get_piece_at(chess.E4) is None
