"""Self-contained chess controller used by the mobile app.

Mirrors ``src/game.py`` so the mobile package can be built with Buildozer
without pulling the rest of the desktop source tree. All rule enforcement
(legal moves, castling, en passant, promotion, check/checkmate/stalemate,
50-move rule, threefold repetition, insufficient material) is delegated to
the ``python-chess`` library.
"""

from typing import List, Optional

import chess


class ChessGame:
    def __init__(self, fen: Optional[str] = None) -> None:
        self.board: chess.Board = chess.Board(fen) if fen else chess.Board()
        self.selected_square: Optional[chess.Square] = None
        self.initial_fen = self.board.fen()
        self.result: Optional[str] = None
        self.termination: Optional[str] = None
        self.last_move: Optional[chess.Move] = None
        self.move_history: List[chess.Move] = []
        self.status_message = "White's turn"
        self._update_status()

    def reset(self) -> None:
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
        return self.board.turn

    @property
    def is_game_over(self) -> bool:
        return self.result is not None or self.board.is_game_over(claim_draw=False)

    def get_piece_at(self, square: chess.Square) -> Optional[chess.Piece]:
        return self.board.piece_at(square)

    def get_legal_destinations(self, square: chess.Square) -> List[chess.Square]:
        if self.is_game_over:
            return []
        piece = self.board.piece_at(square)
        if not piece or piece.color != self.board.turn:
            return []
        return [m.to_square for m in self.board.legal_moves if m.from_square == square]

    def needs_promotion(self, from_sq: chess.Square, to_sq: chess.Square) -> bool:
        piece = self.board.piece_at(from_sq)
        if not piece or piece.piece_type != chess.PAWN:
            return False
        target_rank = chess.square_rank(to_sq)
        if piece.color == chess.WHITE and target_rank == 7:
            return any(
                m.from_square == from_sq and m.to_square == to_sq and m.promotion
                for m in self.board.legal_moves
            )
        if piece.color == chess.BLACK and target_rank == 0:
            return any(
                m.from_square == from_sq and m.to_square == to_sq and m.promotion
                for m in self.board.legal_moves
            )
        return False

    def make_move(
        self,
        from_sq: chess.Square,
        to_sq: chess.Square,
        promotion: Optional[chess.PieceType] = None,
    ) -> bool:
        if self.is_game_over:
            return False
        move = chess.Move(from_sq, to_sq, promotion=promotion)
        if move not in self.board.legal_moves and promotion is None:
            queen = chess.Move(from_sq, to_sq, promotion=chess.QUEEN)
            if queen in self.board.legal_moves:
                move = queen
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

    def undo(self) -> bool:
        if not self.board.move_stack or self.result is not None:
            return False
        self.board.pop()
        self.move_history.pop()
        self.last_move = self.board.peek() if self.board.move_stack else None
        self.selected_square = None
        self._update_status()
        return True

    def resign(self, color: chess.Color) -> bool:
        if self.is_game_over:
            return False
        self.result = "0-1" if color == chess.WHITE else "1-0"
        self.termination = "RESIGNATION"
        self._update_status()
        return True

    def offer_draw(self) -> bool:
        if self.is_game_over:
            return False
        self.result = "1/2-1/2"
        self.termination = "AGREEMENT"
        self._update_status()
        return True

    def claim_draw(self) -> bool:
        if self.is_game_over:
            return False
        if not (self.board.can_claim_threefold_repetition()
                or self.board.can_claim_fifty_moves()):
            return False
        self.result = "1/2-1/2"
        self.termination = "CLAIMED_DRAW"
        self._update_status()
        return True

    def san_history(self) -> List[str]:
        replay = chess.Board(self.initial_fen)
        out: List[str] = []
        for mv in self.move_history:
            out.append(replay.san(mv))
            replay.push(mv)
        return out

    def captured_pieces(self) -> List[chess.Piece]:
        start_counts = {
            (chess.WHITE, chess.PAWN): 8, (chess.WHITE, chess.KNIGHT): 2,
            (chess.WHITE, chess.BISHOP): 2, (chess.WHITE, chess.ROOK): 2,
            (chess.WHITE, chess.QUEEN): 1, (chess.WHITE, chess.KING): 1,
            (chess.BLACK, chess.PAWN): 8, (chess.BLACK, chess.KNIGHT): 2,
            (chess.BLACK, chess.BISHOP): 2, (chess.BLACK, chess.ROOK): 2,
            (chess.BLACK, chess.QUEEN): 1, (chess.BLACK, chess.KING): 1,
        }
        for square in chess.SQUARES:
            p = self.board.piece_at(square)
            if p:
                start_counts[(p.color, p.piece_type)] -= 1
        captured: List[chess.Piece] = []
        for (color, pt), missing in start_counts.items():
            for _ in range(missing):
                captured.append(chess.Piece(pt, color))
        return captured

    def _update_status(self) -> None:
        if self.result is not None and self.termination in (
            "RESIGNATION", "TIMEOUT", "CLAIMED_DRAW", "AGREEMENT"
        ):
            self.status_message = (
                f"{self.termination.replace('_', ' ').title()}: {self.result}"
            )
            return
        if self.board.is_checkmate():
            winner = "Black" if self.board.turn == chess.WHITE else "White"
            self.status_message = f"Checkmate! {winner} wins."
            return
        if self.board.is_stalemate():
            self.status_message = "Draw by stalemate."
            return
        if self.board.is_insufficient_material():
            self.status_message = "Draw by insufficient material."
            return
        if self.result is not None:
            self.status_message = (
                f"{(self.termination or 'Game over').replace('_', ' ').title()}: {self.result}"
            )
            return
        if self.board.can_claim_threefold_repetition():
            self.status_message = "Threefold repetition — draw can be claimed."
            return
        if self.board.can_claim_fifty_moves():
            self.status_message = "Fifty-move rule — draw can be claimed."
            return
        who = "White" if self.board.turn == chess.WHITE else "Black"
        if self.board.is_check():
            self.status_message = f"Check! {who} to move."
        else:
            self.status_message = f"{who} to move"
