"""Colour palette and shared visual tokens for the mobile app.

Kept in its own module so both :mod:`main` and :mod:`widgets` can import
it without pulling in Kivy's full widget layer.
"""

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
    # Interaction feedback constants (alpha values used by widgets.py and
    # the promotion modal). Keeping them here means the whole app can be
    # re-skinned by editing a single file.
    "press_alpha":     0.85,
    "overlay_alpha":   0.08,
}
