"""Pytest config for the mobile test suite.

Puts the ``mobile/`` directory on ``sys.path`` so tests can
``import chess_engine`` without having to turn the mobile app into an
installable package.
"""

import os
import sys

MOBILE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if MOBILE_DIR not in sys.path:
    sys.path.insert(0, MOBILE_DIR)
