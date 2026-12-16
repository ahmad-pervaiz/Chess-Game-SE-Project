import pytest
import chess
from src.formats import export_pgn, import_pgn, import_fen
from src.game import ChessGame


def test_pgn_round_trip():
    game = ChessGame()
    for uci in ("e2e4", "e7e5", "g1f3"):
        move = chess.Move.from_uci(uci)
        assert game.make_move(move.from_square, move.to_square)
    restored = import_pgn(export_pgn(game))
    assert restored.board.fen() == game.board.fen()
    assert restored.san_history() == ["e4", "e5", "Nf3"]


def test_invalid_fen_and_pgn():
    with pytest.raises(ValueError):
        import_fen("not a FEN")
    with pytest.raises(ValueError):
        import_pgn("broken pgn [")
