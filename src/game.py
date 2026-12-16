"""
Game Controller and State Management for Chess Game.

This module encapsulates chess rules and game flow using python-chess.
It maintains clean separation from the presentation (Pygame) layer.
"""

from typing import List, Optional
import chess


class ChessGame:
    """Manages the chess board state, move execution, and turn status."""

    def __init__(self, fen: Optional[str] = None) -> None:
        """Initialize a new chess game or load from an optional FEN string."""
        if fen:
            self.board: chess.Board = chess.Board(fen)
        else:
            self.board = chess.Board()

        self.selected_square: Optional[chess.Square] = None
        self.initial_fen = self.board.fen()
        self.result: Optional[str] = None
        self.termination: Optional[str] = None
        self.last_move: Optional[chess.Move] = None
        self.move_history: List[chess.Move] = []
        self.status_message: str = "White's turn"
        self._update_status()

    def reset(self) -> None:
        """Reset the game to the standard initial position."""
        self.board.reset()
        self.initial_fen = self.board.fen()
        self.result = None
        self.termination = None
        self.selected_square = None
        self.last_move = None
        self.move_history.clear()
        self._update_status()

    @property
    def turn(self) -> chess.Color:
        """Return the active player's color (chess.WHITE or chess.BLACK)."""
        return self.board.turn

    @property
    def is_game_over(self) -> bool:
        """Return True if the game has ended."""
        return self.result is not None or self.board.is_game_over(claim_draw=False)

    def get_piece_at(self, square: chess.Square) -> Optional[chess.Piece]:
        """Return the piece at a given square, or None if empty."""
        return self.board.piece_at(square)

    def get_legal_destinations(self, square: chess.Square) -> List[chess.Square]:
        """Return a list of destination squares the piece at `square` can legally move to."""
        if self.is_game_over:
            return []
        piece = self.board.piece_at(square)
        if not piece or piece.color != self.board.turn:
            return []

        destinations = [
            move.to_square
            for move in self.board.legal_moves
            if move.from_square == square
        ]
        return destinations

    def select_square(self, square: chess.Square) -> bool:
        """
        Handle a square selection event from mouse input.

        - If no square was selected: selects the square if it contains a piece belonging to the active player.
        - If a square was already selected:
          - Clicking the same square deselects it.
          - Clicking another piece of the active player changes the selection.
          - Clicking a legal destination square executes the move.
          - Clicking an invalid destination deselects and reports feedback.

        Returns True if state changed (selection or move executed), False otherwise.
        """
        if self.is_game_over:
            return False

        # Case 1: No piece currently selected
        if self.selected_square is None:
            piece = self.board.piece_at(square)
            if piece and piece.color == self.board.turn:
                self.selected_square = square
                return True
            return False

        # Case 2: Clicking the currently selected square again -> deselect
        if square == self.selected_square:
            self.selected_square = None
            return True

        # Case 3: Clicking another friendly piece -> change selection
        clicked_piece = self.board.piece_at(square)
        if clicked_piece and clicked_piece.color == self.board.turn:
            self.selected_square = square
            return True

        # Case 4: Attempting a move from selected_square to square
        from_sq = self.selected_square
        to_sq = square
        move_success = self.make_move(from_sq, to_sq)
        self.selected_square = None
        if not move_success:
            self.status_message = "Illegal move rejected"
        return True

    def make_move(
        self,
        from_sq: chess.Square,
        to_sq: chess.Square,
        promotion: Optional[chess.PieceType] = None,
    ) -> bool:
        """
        Attempt to execute a move on the board.

        Automatically promotes pawns to Queen if promotion piece type is not specified.
        Returns True if the move was legal and applied, False otherwise.
        """
        if self.is_game_over:
            return False

        # Check standard move
        move = chess.Move(from_sq, to_sq, promotion=promotion)

        # Handle pawn promotion default to Queen if move requires promotion
        if move not in self.board.legal_moves and promotion is None:
            queen_promo_move = chess.Move(from_sq, to_sq, promotion=chess.QUEEN)
            if queen_promo_move in self.board.legal_moves:
                move = queen_promo_move

        if move in self.board.legal_moves:
            self.board.push(move)
            self.last_move = move
            self.move_history.append(move)
            outcome = self.board.outcome(claim_draw=False)
            if outcome:
                self.result = outcome.result()
                self.termination = outcome.termination.name
            self._update_status()
            return True

        return False

    def claim_draw(self) -> bool:
        if self.is_game_over or not (self.board.can_claim_threefold_repetition() or self.board.can_claim_fifty_moves()):
            return False
        self.result, self.termination = "1/2-1/2", "CLAIMED_DRAW"
        self._update_status()
        return True

    def resign(self, color: chess.Color) -> bool:
        if self.is_game_over or color != self.turn:
            return False
        self.result = "0-1" if color == chess.WHITE else "1-0"
        self.termination = "RESIGNATION"
        self._update_status()
        return True

    def timeout(self, color: chess.Color) -> bool:
        if self.is_game_over or color != self.turn:
            return False
        winner = not color
        self.result = ("1-0" if winner == chess.WHITE else "0-1") if not self.board.has_insufficient_material(winner) else "1/2-1/2"
        self.termination = "TIMEOUT"
        self._update_status()
        return True

    def undo(self) -> bool:
        if not self.board.move_stack or self.result is not None:
            return False
        self.board.pop()
        self.move_history.pop()
        self.last_move = self.board.peek() if self.board.move_stack else None
        self.selected_square = None
        self._update_status()
        return True

    def san_history(self) -> List[str]:
        replay = chess.Board(self.initial_fen)
        result = []
        for move in self.move_history:
            result.append(replay.san(move))
            replay.push(move)
        return result

    def _update_status(self) -> None:
        """Update status message based on current board conditions."""
        if self.result is not None and self.termination in ("RESIGNATION", "TIMEOUT", "CLAIMED_DRAW"):
            self.status_message = f"{self.termination.replace('_', ' ').title()}: {self.result}"
        elif self.board.is_checkmate():
            winner = "Black" if self.board.turn == chess.WHITE else "White"
            self.status_message = f"Checkmate! {winner} wins."
        elif self.board.is_stalemate():
            self.status_message = "Draw by stalemate."
        elif self.board.is_insufficient_material():
            self.status_message = "Draw by insufficient material."
        elif self.result is not None:
            self.status_message = f"{(self.termination or 'Game over').replace('_', ' ').title()}: {self.result}"
        elif self.board.can_claim_threefold_repetition() or self.board.can_claim_fifty_moves():
            self.status_message = "Draw may be claimed. " + ("White" if self.board.turn else "Black") + " to move."
        elif self.board.is_check():
            turn_name = "White" if self.board.turn == chess.WHITE else "Black"
            self.status_message = f"Check! {turn_name} is in check."
        else:
            turn_name = "White" if self.board.turn == chess.WHITE else "Black"
            self.status_message = f"{turn_name}'s turn"
