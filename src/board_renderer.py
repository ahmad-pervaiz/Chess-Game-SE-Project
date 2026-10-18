"""
Board Renderer for Chess Game.

Renders the 8x8 chessboard, pieces, move indicators, coordinates,
and status header panel using Pygame.
"""

import os
from typing import Dict, Optional, Tuple
import pygame
import chess
from .game import ChessGame


class BoardRenderer:
    """Handles all drawing and graphical coordinate translation for the chess game."""

    # Dimensions
    SQUARE_SIZE: int = 80
    BOARD_SIZE: int = SQUARE_SIZE * 8  # 640
    HEADER_HEIGHT: int = 80
    WINDOW_WIDTH: int = BOARD_SIZE      # 640
    WINDOW_HEIGHT: int = BOARD_SIZE + HEADER_HEIGHT  # 720

    # Colors
    COLOR_LIGHT_SQ: Tuple[int, int, int] = (238, 238, 210)       # #EEEED2
    COLOR_DARK_SQ: Tuple[int, int, int] = (118, 150, 86)         # #769656
    COLOR_HEADER_BG: Tuple[int, int, int] = (38, 36, 33)         # #262421
    COLOR_TEXT: Tuple[int, int, int] = (245, 245, 245)
    COLOR_TEXT_MUTED: Tuple[int, int, int] = (180, 180, 180)
    COLOR_BTN: Tuple[int, int, int] = (74, 117, 44)              # #4A752C
    COLOR_BTN_HOVER: Tuple[int, int, int] = (90, 141, 53)
    COLOR_BTN_TEXT: Tuple[int, int, int] = (255, 255, 255)
    COLOR_SELECTED: Tuple[int, int, int, int] = (246, 235, 104, 160)
    COLOR_LAST_MOVE: Tuple[int, int, int, int] = (186, 202, 68, 140)
    COLOR_CHECK: Tuple[int, int, int, int] = (235, 60, 60, 170)
    COLOR_HINT_EMPTY: Tuple[int, int, int, int] = (0, 0, 0, 60)
    COLOR_HINT_CAPTURE: Tuple[int, int, int, int] = (0, 0, 0, 80)

    # Unicode fallback symbols
    PIECE_UNICODE = {
        chess.Piece(chess.PAWN, chess.WHITE): "♙",
        chess.Piece(chess.KNIGHT, chess.WHITE): "♘",
        chess.Piece(chess.BISHOP, chess.WHITE): "♗",
        chess.Piece(chess.ROOK, chess.WHITE): "♖",
        chess.Piece(chess.QUEEN, chess.WHITE): "♕",
        chess.Piece(chess.KING, chess.WHITE): "♔",
        chess.Piece(chess.PAWN, chess.BLACK): "♟",
        chess.Piece(chess.KNIGHT, chess.BLACK): "♞",
        chess.Piece(chess.BISHOP, chess.BLACK): "♝",
        chess.Piece(chess.ROOK, chess.BLACK): "♜",
        chess.Piece(chess.QUEEN, chess.BLACK): "♛",
        chess.Piece(chess.KING, chess.BLACK): "♚",
    }

    def __init__(self, assets_dir: Optional[str] = None) -> None:
        """Initialize fonts, assets, and UI element rectangles."""
        if assets_dir is None:
            # Default to src/assets/pieces relative to this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            assets_dir = os.path.join(current_dir, "assets", "pieces")

        self.assets_dir: str = assets_dir
        self.piece_images: Dict[chess.Piece, pygame.Surface] = {}

        # Fonts
        pygame.font.init()
        self.font_title = pygame.font.Font(None, 28)
        self.font_subtitle = pygame.font.Font(None, 20)
        self.font_button = pygame.font.Font(None, 22)
        self.font_coords = pygame.font.Font(None, 18)
        self.font_unicode = pygame.font.Font(None, 52)

        # UI Rectangles
        self.restart_btn_rect = pygame.Rect(self.WINDOW_WIDTH - 130, 20, 110, 40)

        # Load pieces
        self._load_piece_images()

    def _load_piece_images(self) -> None:
        """Load piece image assets from disk into memory, with automatic scaling."""
        symbols = ["P", "N", "B", "R", "Q", "K", "p", "n", "b", "r", "q", "k"]
        for sym in symbols:
            piece = chess.Piece.from_symbol(sym)
            color_prefix = "w" if piece.color == chess.WHITE else "b"
            filename = f"{color_prefix}{piece.symbol().upper()}.png"
            filepath = os.path.join(self.assets_dir, filename)

            if os.path.isfile(filepath):
                try:
                    img = pygame.image.load(filepath).convert_alpha()
                    scaled_img = pygame.transform.smoothscale(
                        img, (self.SQUARE_SIZE, self.SQUARE_SIZE)
                    )
                    self.piece_images[piece] = scaled_img
                except Exception as err:
                    print(f"Warning: Failed to load piece asset {filepath}: {err}")
            else:
                print(f"Notice: Asset file not found at {filepath}, fallback will be used.")

    def square_to_pixel(self, square: chess.Square) -> Tuple[int, int]:
        """Convert a chess.Square (0..63) to top-left (x, y) screen pixels."""
        col = chess.square_file(square)
        row = 7 - chess.square_rank(square)
        x = col * self.SQUARE_SIZE
        y = self.HEADER_HEIGHT + (row * self.SQUARE_SIZE)
        return x, y

    def pixel_to_square(self, x: int, y: int) -> Optional[chess.Square]:
        """
        Convert screen pixel coordinates to chess.Square.
        Returns None if coordinates fall outside the board.
        """
        if y < self.HEADER_HEIGHT or y >= self.WINDOW_HEIGHT:
            return None
        if x < 0 or x >= self.BOARD_SIZE:
            return None

        col = x // self.SQUARE_SIZE
        row = (y - self.HEADER_HEIGHT) // self.SQUARE_SIZE
        rank = 7 - row
        file = col
        return chess.square(file, rank)

    def is_restart_clicked(self, x: int, y: int) -> bool:
        """Check if pixel coordinates are inside the restart button."""
        return self.restart_btn_rect.collidepoint(x, y)

    def draw(self, surface: pygame.Surface, game: ChessGame) -> None:
        """Render the complete application view: header, board, highlights, pieces."""
        self._draw_header(surface, game)
        self._draw_board(surface)
        self._draw_highlights(surface, game)
        self._draw_pieces(surface, game)
        self._draw_coordinates(surface)

    def _draw_header(self, surface: pygame.Surface, game: ChessGame) -> None:
        """Draw top status bar with turn indicator, game state message, and restart button."""
        # Background
        pygame.draw.rect(
            surface,
            self.COLOR_HEADER_BG,
            pygame.Rect(0, 0, self.WINDOW_WIDTH, self.HEADER_HEIGHT),
        )

        # Active turn badge
        turn_circle_color = (250, 250, 250) if game.turn == chess.WHITE else (40, 40, 40)
        turn_border_color = (180, 180, 180)
        pygame.draw.circle(surface, turn_circle_color, (30, 40), 14)
        pygame.draw.circle(surface, turn_border_color, (30, 40), 14, 2)

        # Status title & subtitle
        status_surf = self.font_title.render(game.status_message, True, self.COLOR_TEXT)
        surface.blit(status_surf, (56, 26))

        # Restart / New Game Button
        mouse_pos = pygame.mouse.get_pos()
        btn_color = (
            self.COLOR_BTN_HOVER
            if self.restart_btn_rect.collidepoint(mouse_pos)
            else self.COLOR_BTN
        )
        pygame.draw.rect(surface, btn_color, self.restart_btn_rect, border_radius=6)
        btn_text = self.font_button.render("New Game", True, self.COLOR_BTN_TEXT)
        text_rect = btn_text.get_rect(center=self.restart_btn_rect.center)
        surface.blit(btn_text, text_rect)

    def _draw_board(self, surface: pygame.Surface) -> None:
        """Draw 8x8 alternating light and dark squares."""
        for row in range(8):
            for col in range(8):
                is_light = (row + col) % 2 == 0
                color = self.COLOR_LIGHT_SQ if is_light else self.COLOR_DARK_SQ
                rect = pygame.Rect(
                    col * self.SQUARE_SIZE,
                    self.HEADER_HEIGHT + row * self.SQUARE_SIZE,
                    self.SQUARE_SIZE,
                    self.SQUARE_SIZE,
                )
                pygame.draw.rect(surface, color, rect)

    def _draw_highlights(self, surface: pygame.Surface, game: ChessGame) -> None:
        """Draw highlights for selected square, last move, check, and legal moves."""
        overlay = pygame.Surface(
            (self.WINDOW_WIDTH, self.WINDOW_HEIGHT), pygame.SRCALPHA
        )

        # Highlight last move squares
        if game.last_move:
            for sq in (game.last_move.from_square, game.last_move.to_square):
                x, y = self.square_to_pixel(sq)
                pygame.draw.rect(
                    overlay,
                    self.COLOR_LAST_MOVE,
                    pygame.Rect(x, y, self.SQUARE_SIZE, self.SQUARE_SIZE),
                )

        # Highlight selected square
        if game.selected_square is not None:
            x, y = self.square_to_pixel(game.selected_square)
            pygame.draw.rect(
                overlay,
                self.COLOR_SELECTED,
                pygame.Rect(x, y, self.SQUARE_SIZE, self.SQUARE_SIZE),
            )

        # Highlight King if currently in check
        if game.board.is_check():
            king_sq = game.board.king(game.board.turn)
            if king_sq is not None:
                x, y = self.square_to_pixel(king_sq)
                pygame.draw.rect(
                    overlay,
                    self.COLOR_CHECK,
                    pygame.Rect(x, y, self.SQUARE_SIZE, self.SQUARE_SIZE),
                )

        # Legal move hints for currently selected piece
        if game.selected_square is not None:
            destinations = game.get_legal_destinations(game.selected_square)
            for dest in destinations:
                x, y = self.square_to_pixel(dest)
                cx = x + self.SQUARE_SIZE // 2
                cy = y + self.SQUARE_SIZE // 2
                target_piece = game.get_piece_at(dest)

                if target_piece is None and not game.board.is_en_passant(chess.Move(game.selected_square, dest)):
                    # Empty destination: small circle in center
                    pygame.draw.circle(overlay, self.COLOR_HINT_EMPTY, (cx, cy), 12)
                else:
                    # Capture destination: circular ring around square
                    pygame.draw.circle(
                        overlay,
                        self.COLOR_HINT_CAPTURE,
                        (cx, cy),
                        self.SQUARE_SIZE // 2 - 4,
                        6,
                    )

        surface.blit(overlay, (0, 0))

    def _draw_pieces(self, surface: pygame.Surface, game: ChessGame) -> None:
        """Draw all 32 chess pieces on their corresponding squares."""
        for square in chess.SQUARES:
            piece = game.get_piece_at(square)
            if piece is not None:
                x, y = self.square_to_pixel(square)
                img = self.piece_images.get(piece)
                if img:
                    surface.blit(img, (x, y))
                else:
                    # Graceful Unicode fallback if image asset is unavailable
                    char = self.PIECE_UNICODE.get(piece, piece.symbol())
                    text_color = (255, 255, 255) if piece.color == chess.WHITE else (10, 10, 10)
                    glyph = self.font_unicode.render(char, True, text_color)
                    rect = glyph.get_rect(center=(x + self.SQUARE_SIZE // 2, y + self.SQUARE_SIZE // 2))
                    surface.blit(glyph, rect)

    def _draw_coordinates(self, surface: pygame.Surface) -> None:
        """Subtly render file letters (a-h) and rank numbers (1-8) along edges."""
        files = ["a", "b", "c", "d", "e", "f", "g", "h"]
        ranks = ["1", "2", "3", "4", "5", "6", "7", "8"]

        for col, file_letter in enumerate(files):
            # Bottom row files
            is_light = (7 + col) % 2 == 0
            color = self.COLOR_DARK_SQ if is_light else self.COLOR_LIGHT_SQ
            lbl = self.font_coords.render(file_letter, True, color)
            x = col * self.SQUARE_SIZE + self.SQUARE_SIZE - 14
            y = self.HEADER_HEIGHT + 7 * self.SQUARE_SIZE + self.SQUARE_SIZE - 18
            surface.blit(lbl, (x, y))

        for rank_idx, rank_number in enumerate(ranks):
            # Left column ranks
            row = 7 - rank_idx
            is_light = row % 2 == 0
            color = self.COLOR_DARK_SQ if is_light else self.COLOR_LIGHT_SQ
            lbl = self.font_coords.render(rank_number, True, color)
            x = 4
            y = self.HEADER_HEIGHT + row * self.SQUARE_SIZE + 4
            surface.blit(lbl, (x, y))
