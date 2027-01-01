# Engine notes — what rules the game enforces

Both the desktop build (`src/game.py`) and the mobile build
(`mobile/chess_engine.py`) wrap the `python-chess` library. They accept
only legal moves and keep the full FIDE rule set. This document lists
each rule, where it is handled in the code, and how to exercise it in
play.

## Piece movement

| Rule | Where enforced | Notes |
| --- | --- | --- |
| Pawn single / double push | `chess.Board.legal_moves` | Double push only from the pawn's starting rank, and only if both squares are empty. |
| Pawn capture (diagonal) | `chess.Board.legal_moves` | Capture or en-passant, never straight-forward. |
| Knight jump | `chess.Board.legal_moves` | L-shape; ignores blocking pieces. |
| Bishop / Rook / Queen slides | `chess.Board.legal_moves` | Blocked by any piece in the path. |
| King single step | `chess.Board.legal_moves` | Never into an attacked square. |

The selection UI never offers illegal destinations — it filters
`legal_moves` to the selected square's `from_square`.

## Special moves

- **Castling** (both kingside and queenside) is a legal king move that
  python-chess only emits when the king and the chosen rook have not
  moved, the path is clear, and the king does not cross or land on an
  attacked square. Tapping the king and then two files across triggers
  it.
- **En passant** is a legal pawn capture that python-chess only emits
  on the half-move immediately after the opposing pawn's double push.
- **Promotion** happens whenever a pawn reaches the eighth rank (first
  for Black). The mobile app detects this with
  `ChessGame.needs_promotion(...)` and opens a modal picker; the
  desktop app opens a chooser dialog. Both default to queen if the
  player dismisses the chooser.

## Check, checkmate and stalemate

- **Check** highlights the king in red (mobile) or shows a status line
  (desktop). The rule set refuses any move that would leave the king in
  check.
- **Checkmate** ends the game with the other side as the winner and the
  status line "Checkmate! X wins."
- **Stalemate** ends the game as a draw with "Draw by stalemate."

## Automatic draws

- **Insufficient material** is detected by
  `chess.Board.is_insufficient_material()`: K vs K, K+minor vs K, and
  K+bishop vs K+bishop with same-color bishops all end immediately.

## Claimable draws

These do not end the game automatically; they enable a *Draw* action:

- **Threefold repetition** via `board.can_claim_threefold_repetition()`.
- **Fifty-move rule** via `board.can_claim_fifty_moves()`.

Pressing *Draw* when either is available claims the draw with
termination code `CLAIMED_DRAW`. Pressing *Draw* with neither available
ends the game as an agreed draw (termination code `AGREEMENT`).

## Outside the rule set

- **Resignation** (manual): pressing *Resign* ends the game with the
  other side as the winner and termination code `RESIGNATION`.
- **Timeout** (desktop only, via `src/chess_clock.py`): when a clock
  expires the flagged side loses, except when the other side has
  insufficient material to mate — then the game ends as a draw.

## Writing tests against the rules

`tests/test_chess_rules.py` (desktop) already covers the interesting
paths: legal move filtering, en passant, castling rights after rook
moves, promotion defaulting to queen, threefold repetition flags, and
checkmate/stalemate detection. The mobile build reuses the same
underlying library so the same tests exercise its behaviour.
