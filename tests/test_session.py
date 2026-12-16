import random
import chess
from src.chess_clock import ChessClock
from src.engine import fallback_move, calculate
from src.game import ChessGame
from src.session import GameSession, GameConfig
from src.storage import Storage


class FakeTime:
    value = 0.0

    def __call__(self):
        return self.value


def test_clock_and_illegal_move():
    now = FakeTime()
    session = GameSession(GameConfig(minutes=1, increment=3), now=now)
    now.value = 5
    assert not session.move(chess.Move.from_uci("e2e5"))
    assert session.clock.active == chess.WHITE
    assert session.clock.left(chess.WHITE) == 55
    assert session.move(chess.Move.from_uci("e2e4"))
    assert session.clock.left(chess.WHITE) == 58
    assert session.clock.active == chess.BLACK


def test_restore_preserves_repetition(tmp_path):
    storage = Storage(tmp_path / "db.sqlite3")
    session = GameSession()
    for uci in ["g1f3", "g8f6", "f3g1", "f6g8"] * 2:
        assert session.move(chess.Move.from_uci(uci))
    assert session.game.board.can_claim_threefold_repetition()
    assert not session.game.is_game_over
    storage.save_session(session)
    restored = storage.load_session(session.id)
    assert restored.game.board.can_claim_threefold_repetition()
    assert restored.game.board.fen() == session.game.board.fen()
    assert restored.game.claim_draw()
    storage.record_completed(restored)
    storage.record_completed(restored)
    assert len(storage.recent_games()) == 1
    assert storage.result_counts()["1/2-1/2"] == 1
    storage.close()


def test_automatic_fivefold_draw():
    game = ChessGame()
    cycle = ["g1f3", "g8f6", "f3g1", "f6g8"]
    for uci in cycle * 4:
        move = chess.Move.from_uci(uci)
        assert game.make_move(move.from_square, move.to_square)
    assert game.result == "1/2-1/2"
    assert game.termination == "FIVEFOLD_REPETITION"
    assert game.is_game_over
    assert "Fivefold" in game.status_message


def test_timeout_with_no_mating_material_is_draw():
    game = ChessGame("7k/8/8/8/8/8/8/K7 w - - 0 1")
    # Both sides have only kings; the board is already an automatic draw.
    assert game.is_game_over
    game = ChessGame("7k/8/8/8/8/8/8/K1R5 w - - 0 1")
    assert game.timeout(chess.WHITE)
    assert game.result == "1/2-1/2"


def test_fallback_is_legal():
    board = chess.Board()
    for _ in range(100):
        move = fallback_move(board, random.Random(12))
        assert move in board.legal_moves
        board.push(move)
        if board.is_game_over():
            board.reset()
    reply = calculate(chess.Board(), "Beginner", None, "session", 0, seed=1)
    assert reply.move in chess.Board().legal_moves


def test_rejected_moves_preserve_state_100_iterations():
    rng = random.Random(20261216)
    now = FakeTime()
    session = GameSession(GameConfig(minutes=30), now=now)
    game = session.game
    for iteration in range(100):
        before = (game.board.fen(), game.turn, tuple(game.move_history),
                  game.board.castling_rights, game.board.ep_square,
                  game.board.halfmove_clock, game.board.fullmove_number,
                  session.clock.snapshot())
        # Null moves are never legal in ordinary play.
        square = rng.randrange(64)
        assert not session.move(chess.Move(square, square))
        after = (game.board.fen(), game.turn, tuple(game.move_history),
                 game.board.castling_rights, game.board.ep_square,
                 game.board.halfmove_clock, game.board.fullmove_number,
                 session.clock.snapshot())
        assert before == after, iteration
        if iteration % 10 == 0 and not game.is_game_over:
            legal = list(game.board.legal_moves)
            if legal:
                move = rng.choice(legal)
                assert session.move(move)
