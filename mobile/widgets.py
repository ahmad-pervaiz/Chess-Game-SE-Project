"""Reusable Kivy building blocks for the mobile app.

Extracted from :mod:`main` so the entry-point file can focus on the
board widget and the app shell.
"""

from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button

from theme import THEME


class RoundedPanel(BoxLayout):
    """A BoxLayout with a soft rounded fill, used for cards and bars."""

    def __init__(self, fill=THEME["panel"], radius=dp(14), **kwargs):
        super().__init__(**kwargs)
        self._fill = fill
        self._radius = radius
        with self.canvas.before:
            self._color = Color(*fill)
            self._rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[radius]
            )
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
            self._rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(10)]
            )
        self.bind(pos=self._sync, size=self._sync, state=self._pressed)

    def _sync(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def _pressed(self, _widget, state):
        if state == "down":
            base = THEME["danger"] if self._danger else THEME["accent"]
            self._color.rgba = (base[0], base[1], base[2], THEME["press_alpha"])
        else:
            self._color.rgba = self._bg
