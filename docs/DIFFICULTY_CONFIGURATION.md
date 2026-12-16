# Difficulty configuration

Seven named levels map to Stockfish skill level and per-move search time in `src/engine.py`. These are product categories, not measured Elo ratings. The fallback scores captures, promotions, checks, and, at higher levels, immediate reply captures. Stronger levels choose from progressively fewer top-scored moves. This heuristic is limited and does not match Stockfish strength.
