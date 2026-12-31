"""Chess Game — Android/Mobile build (Kivy).

Entry point for both the Android APK (via Buildozer) and desktop testing
(``python mobile/main.py``). Rule enforcement lives in :mod:`chess_engine`
which wraps the ``python-chess`` library and therefore supports every rule
of standard chess: castling, en passant, promotion, check, checkmate,
stalemate, insufficient material, fifty-move rule and threefold repetition.
"""

from __future__ import annotations

import os
import sys
from typing import List, Optional

import chess
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty, NumericProperty, ObjectProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

# Keep the relative import working whether launched as a script or module.
if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chess_engine import ChessGame  # noqa: E402


# ---------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------
THEME = {
    "bg":            (0.09, 0.10, 0.12, 1),
    "panel":         (0.14, 0.15, 0.18, 1),
    "panel_soft":    (0.18, 0.19, 0.23, 1),
    "text":          (0.95, 0.96, 0.98, 1),
    "muted":         (0.68, 0.70, 0.75, 1),
    "accent":        (0.47, 0.72, 0.36, 1),
    "accent_soft":   (0.47, 0.72, 0.36, 0.35),
    "danger":        (0.86, 0.33, 0.33, 1),
    "warning":       (0.95, 0.70, 0.25, 1),
    "light_sq":      (0.92, 0.86, 0.73, 1),   # warm cream
    "dark_sq":       (0.46, 0.33, 0.24, 1),   # walnut
    "sel":           (0.98, 0.84, 0.32, 0.55),
    "last_move":     (0.95, 0.80, 0.30, 0.38),
    "legal_dot":     (0.17, 0.45, 0.17, 0.55),
    "capture_ring":  (0.86, 0.33, 0.33, 0.70),
    "check":         (0.90, 0.25, 0.25, 0.55),
    "border":        (0.08, 0.08, 0.09, 1),
}

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "pieces")

PIECE_FILES = {
    (chess.WHITE, chess.PAWN):   "wP.png",
    (chess.WHITE, chess.KNIGHT): "wN.png",
    (chess.WHITE, chess.BISHOP): "wB.png",
    (chess.WHITE, chess.ROOK):   "wR.png",
    (chess.WHITE, chess.QUEEN):  "wQ.png",
    (chess.WHITE, chess.KING):   "wK.png",
    (chess.BLACK, chess.PAWN):   "bP.png",
    (chess.BLACK, chess.KNIGHT): "bN.png",
    (chess.BLACK, chess.BISHOP): "bB.png",
    (chess.BLACK, chess.ROOK):   "bR.png",
    (chess.BLACK, chess.QUEEN):  "bQ.png",
    (chess.BLACK, chess.KING):   "bK.png",
}


def piece_source(piece: chess.Piece) -> str:
    return os.path.join(ASSETS_DIR, PIECE_FILES[(piece.color, piece.piece_type)])


# ---------------------------------------------------------------------------
# UI primitives
# ---------------------------------------------------------------------------
class RoundedPanel(BoxLayout):
    """A BoxLayout with a soft rounded fill, used for cards and bars."""

    def __init__(self, fill=THEME["panel"], radius=dp(14), **kwargs):
        super().__init__(**kwargs)
        self._fill = fill
        self._radius = radius
        with self.canvas.before:
            self._color = Color(*fill)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size,
                                          radius=[radius])
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size


class FlatButton(Button):
    """A flat, minimal button sized for touch."""

    def __init__(self, label: str, *, danger: bool = False, **kwargs):
        super().__init__(
            text=label,
            background_normal="",
            background_down="",
            background_color=(0, 0, 0, 0),
            color=THEME["text"],
            font_size=sp(15),
            bold=True,
            size_hint_y=None,
            height=dp(44),
            **kwargs,
        )
        self._danger = danger
        self._bg = THEME["danger"] if danger else THEME["panel_soft"]
        with self.canvas.before:
            self._color = Color(*self._bg)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size,
                                          radius=[dp(10)])
        self.bind(pos=self._sync, size=self._sync, state=self._pressed)

    def _sync(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def _pressed(self, _widget, state):
        if state == "down":
            base = THEME["danger"] if self._danger else THEME["accent"]
            self._color.rgba = (base[0], base[1], base[2], 0.85)
        else:
            self._color.rgba = self._bg


# ---------------------------------------------------------------------------
# Board widget
# ---------------------------------------------------------------------------
class BoardWidget(Widget):
    """Draws the 8×8 board, pieces, highlights and dispatches taps.

    Parent must set ``on_square_tap(square)``.
    """

    flipped = BooleanProperty(False)

    def __init__(self, game: ChessGame, on_tap, **kwargs):
        super().__init__(**kwargs)
        self.game = game
        self.on_tap = on_tap
        self._piece_images: dict = {}
        self.bind(pos=self._redraw, size=self._redraw, flipped=self._redraw)

    # --- geometry -------------------------------------------------------
    def _board_rect(self):
        side = min(self.width, self.height)
        x = self.x + (self.width - side) / 2
        y = self.y + (self.height - side) / 2
        return x, y, side

    def _square_rect(self, square: chess.Square):
        x, y, side = self._board_rect()
        cell = side / 8
        file_ = chess.square_file(square)
        rank = chess.square_rank(square)
        if self.flipped:
            col = 7 - file_
            row = rank
        else:
            col = file_
            row = 7 - rank
        return x + col * cell, y + (7 - row) * cell, cell

    def _square_from_pos(self, px, py) -> Optional[int]:
        """Map a Kivy pixel coordinate to a chess square index, honoring flip.

        In the not-flipped view white sits at the bottom, so the bottom row
        (low y) is rank 0 and the left column (low x) is file 0. When
        flipped, both axes invert.
        """
        x, y, side = self._board_rect()
        if not (x <= px <= x + side and y <= py <= y + side):
            return None
        cell = side / 8
        col = int(max(0, min(7, (px - x) / cell)))   # 0 = left,  7 = right
        row = int(max(0, min(7, (py - y) / cell)))   # 0 = bottom,7 = top
        if self.flipped:
            file_ = 7 - col
            rank = 7 - row
        else:
            file_ = col
            rank = row
        return chess.square(file_, rank)

    # --- drawing --------------------------------------------------------
    def _redraw(self, *_):
        self.canvas.clear()
        self._piece_images.clear()
        self.clear_widgets()
        with self.canvas:
            self._draw_board()
            self._draw_highlights()
        self._draw_pieces()
        self._draw_coords()

    def _draw_board(self):
        x, y, side = self._board_rect()
        Color(*THEME["border"])
        Rectangle(pos=(x - dp(6), y - dp(6)), size=(side + dp(12), side + dp(12)))
        cell = side / 8
        for row in range(8):
            for col in range(8):
                light = (row + col) % 2 == 0
                Color(*(THEME["light_sq"] if light else THEME["dark_sq"]))
                Rectangle(pos=(x + col * cell, y + row * cell),
                          size=(cell, cell))

    def _draw_highlights(self):
        g = self.game
        # Last move
        if g.last_move:
            for sq in (g.last_move.from_square, g.last_move.to_square):
                sx, sy, c = self._square_rect(sq)
                Color(*THEME["last_move"])
                Rectangle(pos=(sx, sy), size=(c, c))
        # Check: red glow on the king in check
        if g.board.is_check():
            king_sq = g.board.king(g.board.turn)
            if king_sq is not None:
                sx, sy, c = self._square_rect(king_sq)
                Color(*THEME["check"])
                Rectangle(pos=(sx, sy), size=(c, c))
        # Selected square + legal destinations
        sel = g.selected_square
        if sel is not None:
            sx, sy, c = self._square_rect(sel)
            Color(*THEME["sel"])
            Rectangle(pos=(sx, sy), size=(c, c))
            for dest in g.get_legal_destinations(sel):
                dx, dy, dc = self._square_rect(dest)
                target_piece = g.board.piece_at(dest)
                if target_piece is not None:
                    # Capture: ring the square
                    Color(*THEME["capture_ring"])
                    Line(rectangle=(dx + dp(2), dy + dp(2),
                                    dc - dp(4), dc - dp(4)), width=dp(2.4))
                else:
                    Color(*THEME["legal_dot"])
                    r = dc * 0.18
                    Ellipse(pos=(dx + dc / 2 - r, dy + dc / 2 - r),
                            size=(r * 2, r * 2))

    def _draw_pieces(self):
        for square in chess.SQUARES:
            piece = self.game.board.piece_at(square)
            if not piece:
                continue
            sx, sy, c = self._square_rect(square)
            pad = c * 0.06
            img = Image(
                source=piece_source(piece),
                pos=(sx + pad, sy + pad),
                size=(c - pad * 2, c - pad * 2),
                size_hint=(None, None),
                fit_mode="contain",
                mipmap=True,
            )
            self._piece_images[square] = img
            self.add_widget(img)

    def _draw_coords(self):
        x, y, side = self._board_rect()
        cell = side / 8
        files = "abcdefgh"
        ranks = "12345678"
        for i in range(8):
            file_label = files[7 - i] if self.flipped else files[i]
            rank_label = ranks[i] if self.flipped else ranks[7 - i]
            # File labels along bottom
            lbl_f = Label(
                text=file_label, font_size=sp(10), bold=True,
                color=THEME["muted"],
                size=(cell, dp(14)), size_hint=(None, None),
                pos=(x + i * cell, y - dp(16)),
                halign="center", valign="middle",
            )
            lbl_f.text_size = lbl_f.size
            self.add_widget(lbl_f)
            # Rank labels along left
            lbl_r = Label(
                text=rank_label, font_size=sp(10), bold=True,
                color=THEME["muted"],
                size=(dp(14), cell), size_hint=(None, None),
                pos=(x - dp(18), y + (7 - i) * cell),
                halign="center", valign="middle",
            )
            lbl_r.text_size = lbl_r.size
            self.add_widget(lbl_r)

    # --- input ----------------------------------------------------------
    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)
        sq = self._square_from_pos(*touch.pos)
        if sq is not None and callable(self.on_tap):
            self.on_tap(sq)
            return True
        return super().on_touch_down(touch)


# ---------------------------------------------------------------------------
# Modals
# ---------------------------------------------------------------------------
class PromotionPopup(ModalView):
    def __init__(self, color: chess.Color, on_choice, **kwargs):
        super().__init__(
            size_hint=(None, None),
            size=(dp(300), dp(140)),
            background_color=(0, 0, 0, 0),
            auto_dismiss=False,
            **kwargs,
        )
        self.on_choice = on_choice
        root = RoundedPanel(orientation="vertical",
                            padding=dp(14), spacing=dp(10),
                            fill=THEME["panel"])
        root.add_widget(Label(
            text="Promote pawn to:", color=THEME["text"],
            size_hint_y=None, height=dp(24),
            font_size=sp(15), bold=True,
        ))
        row = BoxLayout(orientation="horizontal", spacing=dp(8),
                        size_hint_y=None, height=dp(72))
        for piece_type in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT):
            btn_wrap = RoundedPanel(fill=THEME["panel_soft"], radius=dp(10))
            img = Image(
                source=piece_source(chess.Piece(piece_type, color)),
                fit_mode="contain", mipmap=True,
            )
            btn_wrap.add_widget(img)
            # Transparent button sits on top for touch
            overlay = Button(background_normal="", background_down="",
                             background_color=(1, 1, 1, 0.08),
                             text="", size_hint=(1, 1))
            overlay.bind(on_release=lambda _b, pt=piece_type: self._pick(pt))
            btn_wrap.add_widget(overlay)
            row.add_widget(btn_wrap)
        root.add_widget(row)
        self.add_widget(root)

    def _pick(self, piece_type: int):
        self.dismiss()
        self.on_choice(piece_type)


class GameOverPopup(ModalView):
    def __init__(self, title: str, subtitle: str, on_new_game, **kwargs):
        super().__init__(
            size_hint=(None, None),
            size=(dp(300), dp(180)),
            background_color=(0, 0, 0, 0),
            auto_dismiss=False,
            **kwargs,
        )
        root = RoundedPanel(orientation="vertical", padding=dp(18),
                            spacing=dp(10), fill=THEME["panel"])
        root.add_widget(Label(
            text=title, color=THEME["accent"], bold=True,
            font_size=sp(20),
            size_hint_y=None, height=dp(28),
        ))
        root.add_widget(Label(
            text=subtitle, color=THEME["text"],
            font_size=sp(14),
            size_hint_y=None, height=dp(24),
        ))
        row = BoxLayout(orientation="horizontal", spacing=dp(10))
        close_btn = FlatButton("Close")
        new_btn = FlatButton("New Game")
        close_btn.bind(on_release=lambda *_: self.dismiss())

        def _new(*_):
            self.dismiss()
            on_new_game()

        new_btn.bind(on_release=_new)
        row.add_widget(close_btn)
        row.add_widget(new_btn)
        root.add_widget(row)
        self.add_widget(root)


# ---------------------------------------------------------------------------
# Main screen
# ---------------------------------------------------------------------------
class CapturedStrip(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(
            orientation="horizontal", spacing=dp(2),
            size_hint_y=None, height=dp(26),
            **kwargs,
        )

    def set_pieces(self, pieces):
        self.clear_widgets()
        for p in pieces:
            img = Image(
                source=piece_source(p),
                size_hint=(None, 1), width=dp(22),
                fit_mode="contain", mipmap=True,
            )
            self.add_widget(img)
        self.add_widget(Widget())  # spacer


class ChessRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.padding = dp(10)
        self.spacing = dp(10)

        with self.canvas.before:
            Color(*THEME["bg"])
            self._bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._sync_bg, size=self._sync_bg)

        self.game = ChessGame()

        # Top bar
        self.top_bar = RoundedPanel(orientation="horizontal",
                                    size_hint_y=None, height=dp(56),
                                    padding=[dp(14), dp(8)], spacing=dp(10),
                                    fill=THEME["panel"])
        title = Label(text="[b]Chess[/b]", markup=True,
                      color=THEME["text"], font_size=sp(18),
                      size_hint_x=None, width=dp(70), halign="left",
                      valign="middle")
        title.bind(size=lambda w, *_: setattr(w, "text_size", w.size))
        self.turn_label = Label(
            text="White to move", color=THEME["muted"], font_size=sp(14),
            halign="right", valign="middle",
        )
        self.turn_label.bind(size=lambda w, *_: setattr(w, "text_size", w.size))
        self.top_bar.add_widget(title)
        self.top_bar.add_widget(self.turn_label)
        self.add_widget(self.top_bar)

        # Captured strip (black pieces white has captured)
        self.cap_top = CapturedStrip()
        self.add_widget(self.cap_top)

        # Board fills the vertical space between the captured strips.
        # The BoardWidget centers a square inside whatever rectangle it
        # is given, so the layout stays correct in both portrait and
        # landscape.
        self.board = BoardWidget(
            self.game, on_tap=self._handle_square_tap,
            size_hint=(1, 1),
        )
        self.add_widget(self.board)

        # Captured strip (white pieces black has captured)
        self.cap_bottom = CapturedStrip()
        self.add_widget(self.cap_bottom)

        # Status bar
        status_bar = RoundedPanel(orientation="horizontal",
                                  size_hint_y=None, height=dp(44),
                                  padding=[dp(14), dp(8)], spacing=dp(10),
                                  fill=THEME["panel_soft"])
        self.status_label = Label(
            text=self.game.status_message, color=THEME["text"],
            font_size=sp(14), halign="left", valign="middle",
        )
        self.status_label.bind(size=lambda w, *_: setattr(w, "text_size", w.size))
        status_bar.add_widget(self.status_label)
        self.add_widget(status_bar)

        # Move list (scrollable, single line of SANs grouped by move number)
        moves_wrap = RoundedPanel(orientation="vertical",
                                  size_hint_y=None, height=dp(56),
                                  padding=[dp(10), dp(6)], fill=THEME["panel"])
        self.moves_scroll = ScrollView(size_hint=(1, 1), bar_width=dp(2),
                                       do_scroll_x=True, do_scroll_y=False)
        self.moves_label = Label(
            text="", color=THEME["muted"], font_size=sp(13),
            halign="left", valign="middle",
            size_hint_x=None,
        )
        self.moves_label.bind(
            texture_size=lambda w, ts: setattr(w, "size", ts) or setattr(w, "width", ts[0]))
        self.moves_scroll.add_widget(self.moves_label)
        moves_wrap.add_widget(self.moves_scroll)
        self.add_widget(moves_wrap)

        # Controls
        controls = BoxLayout(orientation="horizontal", spacing=dp(8),
                             size_hint_y=None, height=dp(48))
        self.btn_new = FlatButton("New")
        self.btn_undo = FlatButton("Undo")
        self.btn_flip = FlatButton("Flip")
        self.btn_draw = FlatButton("Draw")
        self.btn_resign = FlatButton("Resign", danger=True)
        for b in (self.btn_new, self.btn_undo, self.btn_flip,
                  self.btn_draw, self.btn_resign):
            controls.add_widget(b)
        self.btn_new.bind(on_release=lambda *_: self._new_game())
        self.btn_undo.bind(on_release=lambda *_: self._undo())
        self.btn_flip.bind(on_release=lambda *_: self._flip())
        self.btn_draw.bind(on_release=lambda *_: self._draw())
        self.btn_resign.bind(on_release=lambda *_: self._resign())
        self.add_widget(controls)

        Clock.schedule_once(lambda *_: self._refresh(), 0)

    # --- events ---------------------------------------------------------
    def _sync_bg(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size

    def _handle_square_tap(self, square: int):
        g = self.game
        if g.is_game_over:
            return
        # Selection semantics mirroring desktop:
        if g.selected_square is None:
            piece = g.board.piece_at(square)
            if piece and piece.color == g.board.turn:
                g.selected_square = square
            self._refresh()
            return
        if square == g.selected_square:
            g.selected_square = None
            self._refresh()
            return
        clicked = g.board.piece_at(square)
        if clicked and clicked.color == g.board.turn:
            g.selected_square = square
            self._refresh()
            return
        from_sq = g.selected_square
        if g.needs_promotion(from_sq, square):
            def _after(piece_type):
                g.make_move(from_sq, square, promotion=piece_type)
                g.selected_square = None
                self._refresh()
                self._maybe_game_over()
            PromotionPopup(g.board.turn, _after).open()
            return
        ok = g.make_move(from_sq, square)
        g.selected_square = None
        if not ok:
            g.status_message = "Illegal move"
        self._refresh()
        self._maybe_game_over()

    def _new_game(self):
        self.game.reset()
        self._refresh()

    def _undo(self):
        self.game.undo()
        self._refresh()

    def _flip(self):
        self.board.flipped = not self.board.flipped

    def _draw(self):
        if self.game.claim_draw() or self.game.offer_draw():
            self._refresh()
            self._maybe_game_over()

    def _resign(self):
        self.game.resign(self.game.turn)
        self._refresh()
        self._maybe_game_over()

    # --- rendering helpers ---------------------------------------------
    def _refresh(self):
        g = self.game
        self.board._redraw()
        turn_text = (
            "Game over" if g.is_game_over else
            ("White" if g.turn == chess.WHITE else "Black") + " to move"
        )
        self.turn_label.text = turn_text
        self.status_label.text = g.status_message
        if g.board.is_check() and not g.is_game_over:
            self.status_label.color = THEME["warning"]
        elif g.is_game_over:
            self.status_label.color = THEME["accent"]
        else:
            self.status_label.color = THEME["text"]
        # Captured pieces (split by color)
        captured = g.captured_pieces()
        by_white = [p for p in captured if p.color == chess.BLACK]
        by_black = [p for p in captured if p.color == chess.WHITE]
        self.cap_top.set_pieces(by_black)      # top shows what Black has taken
        self.cap_bottom.set_pieces(by_white)   # bottom shows what White has taken
        # Move list as "1. e4 e5  2. Nf3 Nc6 ..."
        sans = g.san_history()
        parts: List[str] = []
        for i in range(0, len(sans), 2):
            no = i // 2 + 1
            white = sans[i]
            black = sans[i + 1] if i + 1 < len(sans) else ""
            parts.append(f"{no}. {white} {black}".strip())
        self.moves_label.text = "   ".join(parts)

    def _maybe_game_over(self):
        g = self.game
        if not g.is_game_over:
            return
        if g.board.is_checkmate():
            winner = "Black" if g.board.turn == chess.WHITE else "White"
            title = "Checkmate"
            subtitle = f"{winner} wins."
        elif g.termination == "RESIGNATION":
            winner = "Black" if g.result == "0-1" else "White"
            title = "Resignation"
            subtitle = f"{winner} wins."
        elif g.result == "1/2-1/2":
            title = "Draw"
            subtitle = g.status_message
        else:
            title = "Game Over"
            subtitle = g.status_message
        GameOverPopup(title, subtitle, on_new_game=self._new_game).open()


class ChessApp(App):
    title = "Chess"

    def build(self):
        # A sensible desktop test size; on Android the window is full-screen.
        if not any("ANDROID_ARGUMENT" in k for k in os.environ):
            Window.size = (420, 780)
            Window.clearcolor = THEME["bg"]
        return ChessRoot()


if __name__ == "__main__":
    ChessApp().run()
