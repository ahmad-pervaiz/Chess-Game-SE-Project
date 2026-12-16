"""Resizable Pygame dashboard and live chess interface."""

import chess
import pygame
from .board_renderer import BoardRenderer
from .engine import EngineWorker, LEVELS
from .session import GameSession, GameConfig
from .storage import Storage, data_directory
from .formats import export_pgn

BG, PANEL, TEXT, GREEN = (17, 19, 24), (32, 36, 44), (241, 243, 245), (129, 182, 76)


class Desktop:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((1280, 800), pygame.RESIZABLE)
        pygame.display.set_caption("ChessGame")
        self.font = pygame.font.Font(None, 26)
        self.big = pygame.font.Font(None, 44)
        self.frame_clock = pygame.time.Clock()
        self.storage = Storage()
        self.engine = EngineWorker()
        self.pieces = BoardRenderer().piece_images
        self.scaled = {}
        self.page, self.session, self.selected, self.promotion = "Home", None, None, None
        self.mode, self.level, self.time, self.color = 0, 2, 0, 0
        self.modes = ["Human vs Human", "Human vs Computer", "Computer vs Computer", "Practice"]
        self.times = [("Unlimited", None, 0), ("3+2", 3, 2), ("5+0", 5, 0), ("10+0", 10, 0), ("15+10", 15, 10)]
        self.flip, self.recorded = False, False
        self.paused = False
        self.last_auto_move_at = 0
        self.buttons = []
        self.notice = ""
        self.home_cache = None
        self.history_cache = None

    def text(self, value, x, y, color=TEXT, big=False):
        self.window.blit((self.big if big else self.font).render(str(value), True, color), (x, y))

    def button(self, title, rect, action, primary=False):
        rect = pygame.Rect(rect)
        color = GREEN if primary else (62, 70, 78) if rect.collidepoint(pygame.mouse.get_pos()) else (43, 50, 59)
        pygame.draw.rect(self.window, color, rect, border_radius=10)
        image = self.font.render(title, True, BG if primary else TEXT)
        self.window.blit(image, image.get_rect(center=rect.center))
        self.buttons.append((rect, action))

    def start(self):
        _, minutes, increment = self.times[self.time]
        mode = ("human", "computer", "auto", "practice")[self.mode]
        color = chess.WHITE if self.color == 0 else chess.BLACK
        self.session = GameSession(GameConfig(mode, list(LEVELS)[self.level], color, minutes, increment))
        self.flip = mode == "computer" and color == chess.BLACK
        self.recorded = False
        self.paused = False
        self.page = "Game"
        self.storage.save_session(self.session)
        self.home_cache = None
        if mode in ("computer", "auto") and not self.engine.path:
            self.notice = "Stockfish unavailable; fallback opponent active"

    def resume(self):
        game_id = self.storage.latest_session_id()
        if game_id:
            try:
                self.session = self.storage.load_session(game_id)
                self.page = "Game"
                self.recorded = False
                self.paused = self.session.clock.active is None
                self.home_cache = None
            except (ValueError, KeyError) as error:
                self.notice = f"Cannot load saved game: {error}"

    def finish(self):
        if self.session.game.result and not self.recorded:
            self.storage.record_completed(self.session)
            self.recorded = True
            self.home_cache = None
            self.history_cache = None

    def move(self, move):
        if self.session.move(move):
            if self.session.config.mode == "auto":
                self.last_auto_move_at = pygame.time.get_ticks()
            self.selected = self.promotion = None
            self.storage.save_session(self.session)
            self.home_cache = None
            self.finish()
        else:
            if self.session.game.result:
                self.finish()
            else:
                self.notice = "Illegal move"

    def computer_turn(self):
        config = self.session.config
        return config.mode == "auto" or (config.mode == "computer" and self.session.game.turn != config.human_color)

    def update(self):
        if self.page != "Game" or not self.session:
            return
        if self.paused:
            # A completed proposal is ignored; it will be recalculated on resume.
            self.engine.poll()
            return
        if self.session.tick():
            self.finish()
        if self.session.game.is_game_over:
            return
        try:
            reply = self.engine.poll()
            if reply and (reply.session_id, reply.position_id) == (self.session.id, self.session.position_id):
                if reply.move in self.session.game.board.legal_moves:
                    self.move(reply.move)
                if reply.error:
                    self.notice = "Stockfish failed; fallback opponent active"
        except Exception:
            self.notice = "Engine failed"
        if (self.computer_turn() and not self.engine.pending and
                (self.session.config.mode != "auto" or
                 pygame.time.get_ticks() - self.last_auto_move_at >= 500)):
            self.engine.request(self.session.game.board, self.session.config.difficulty,
                                self.session.id, self.session.position_id)

    def geometry(self):
        w, h = self.window.get_size()
        self.size = max(40, min((w - 550) // 8, (h - 155) // 8))
        self.board_rect = pygame.Rect(215, 92, 8 * self.size, 8 * self.size)

    def square_at(self, pos):
        if not self.board_rect.collidepoint(pos):
            return None
        file = (pos[0] - self.board_rect.x) // self.size
        row = (pos[1] - self.board_rect.y) // self.size
        return chess.square(7 - file if self.flip else file, row if self.flip else 7 - row)

    def click_board(self, pos):
        square = self.square_at(pos)
        if square is None or self.session.game.is_game_over or self.computer_turn():
            return
        board = self.session.game.board
        if self.selected is not None:
            moves = [m for m in board.legal_moves if m.from_square == self.selected and m.to_square == square]
            if moves:
                if any(m.promotion for m in moves):
                    self.promotion = (self.selected, square)
                else:
                    self.move(moves[0])
                return
        piece = board.piece_at(square)
        self.selected = square if piece and piece.color == board.turn else None

    def draw_board(self):
        board = self.session.game.board
        for square in chess.SQUARES:
            file, rank = chess.square_file(square), chess.square_rank(square)
            x = self.board_rect.x + (7 - file if self.flip else file) * self.size
            y = self.board_rect.y + (rank if self.flip else 7 - rank) * self.size
            rect = pygame.Rect(x, y, self.size, self.size)
            pygame.draw.rect(self.window, (235, 236, 208) if (file + rank) % 2 else (119, 149, 86), rect)
            if self.session.game.last_move and square in (self.session.game.last_move.from_square, self.session.game.last_move.to_square):
                pygame.draw.rect(self.window, (223, 195, 56), rect, 3)
            if square == self.selected:
                pygame.draw.rect(self.window, (245, 220, 85), rect, 4)
            if board.is_check() and square == board.king(board.turn):
                pygame.draw.rect(self.window, (239, 68, 68), rect, 4)
            if self.selected is not None and square in self.session.game.get_legal_destinations(self.selected):
                pygame.draw.circle(self.window, (50, 70, 50), rect.center, max(6, self.size // 8))
            piece = board.piece_at(square)
            if piece:
                image = self.pieces.get(piece)
                if image:
                    key = (piece, self.size)
                    if key not in self.scaled:
                        self.scaled[key] = pygame.transform.smoothscale(image, (self.size, self.size))
                    self.window.blit(self.scaled[key], rect)
                else:
                    self.text(piece.symbol(), x + 10, y + 10, TEXT if piece.color else BG)

    def clock_text(self, color):
        remaining = self.session.clock.left(color)
        return "Unlimited" if remaining is None else f"{int(remaining // 60):02d}:{int(remaining % 60):02d}"

    def draw_game(self):
        self.geometry()
        rect = self.board_rect
        self.text(f"Black   {self.clock_text(chess.BLACK)}", rect.x, 55)
        self.draw_board()
        self.text(f"White   {self.clock_text(chess.WHITE)}", rect.x, rect.bottom + 14)
        x = rect.right + 22
        pygame.draw.rect(self.window, PANEL, (x, rect.y, self.window.get_width() - x - 20, rect.height), border_radius=12)
        self.text(self.session.game.status_message[:27], x + 15, rect.y + 18)
        self.text("Moves", x + 15, rect.y + 68, GREEN)
        history = self.session.game.san_history()
        lines = max(1, (rect.height - 260) // 27)
        visible = history[-2 * lines:]
        for i in range(0, len(visible), 2):
            number = (len(history) - len(visible) + i) // 2 + 1
            line = f"{number}. {visible[i]}"
            if i + 1 < len(visible):
                line += f"   {visible[i + 1]}"
            self.text(line, x + 15, rect.y + 103 + i // 2 * 27)
        y = rect.bottom - 167
        self.button("Flip", (x + 12, y, 90, 36), lambda: setattr(self, "flip", not self.flip))
        self.button("Save", (x + 108, y, 90, 36), lambda: self.storage.save_session(self.session))
        if self.session.config.mode == "auto":
            self.button("Resume" if self.paused else "Pause", (x + 12, y + 42, 115, 36),
                        self.toggle_pause)
            self.button("Stop", (x + 133, y + 42, 80, 36), self.stop_auto)
        else:
            self.button("Claim draw", (x + 12, y + 42, 115, 36), self.claim_draw)
            self.button("Resign", (x + 133, y + 42, 80, 36), self.resign)
        self.button("Export PGN", (x + 12, y + 84, 201, 36), self.export_current)
        self.button("New game", (x + 12, y + 126, 201, 36), lambda: setattr(self, "page", "Play"), True)
        if self.promotion:
            self.draw_promotion()

    def draw_promotion(self):
        w, h = self.window.get_size()
        x, y = w // 2 - 184, h // 2 - 65
        pygame.draw.rect(self.window, PANEL, (x, y, 368, 130), border_radius=12)
        self.text("Choose promotion", x + 18, y + 16)
        for i, (title, kind) in enumerate((("Q", chess.QUEEN), ("R", chess.ROOK),
                                           ("B", chess.BISHOP), ("N", chess.KNIGHT))):
            self.button(title, (x + 12 + 89 * i, y + 60, 82, 45), lambda k=kind: self.promote(k), True)

    def promote(self, kind):
        start, end = self.promotion
        self.move(chess.Move(start, end, promotion=kind))

    def claim_draw(self):
        if self.session.game.claim_draw():
            self.session.clock.pause()
            self.finish()
        else:
            self.notice = "No draw claim is available"

    def resign(self):
        if self.session.game.resign(self.session.game.turn):
            self.session.clock.pause()
            self.finish()

    def stop_auto(self):
        if not self.paused:
            self.toggle_pause()
        self.storage.save_session(self.session)
        self.home_cache = None
        self.page = "Home"

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.session.clock.pause()
        else:
            self.session.clock.start(self.session.game.turn)

    def export_current(self):
        directory = data_directory() / "exports"
        directory.mkdir(parents=True, exist_ok=True)
        target = directory / f"{self.session.id}.pgn"
        target.write_text(export_pgn(self.session.game), encoding="utf-8")
        self.notice = f"PGN saved: {target.name}"

    def draw(self):
        self.window.fill(BG)
        self.buttons = []
        w, h = self.window.get_size()
        pygame.draw.rect(self.window, (24, 27, 34), (0, 0, 190, h))
        self.text("CHESSGAME", 18, 26, GREEN)
        for i, title in enumerate(("Home", "Play", "Game", "History")):
            if title != "Game" or self.session:
                self.button(title, (12, 110 + 54 * i, 166, 42),
                            lambda p=title: setattr(self, "page", p), title == self.page)
        if self.page == "Home":
            if self.home_cache is None:
                self.home_cache = (self.storage.latest_session_id(),
                                   self.storage.recent_games(5), self.storage.result_counts())
            latest, games, counts = self.home_cache
            self.text("Welcome to ChessGame", 230, 38, big=True)
            self.text("Local chess, with your games saved on this computer.", 230, 90)
            for i, title in enumerate(("Play Computer", "Local Multiplayer")):
                x = 230 + i * max(300, (w - 250) // 2)
                pygame.draw.rect(self.window, PANEL, (x, 150, max(275, (w - 280) // 2 - 15), 165), border_radius=12)
                self.text(title, x + 20, 178)
                self.button("Configure game", (x + 20, 254, 175, 42), lambda mode=i: self.select_mode(mode), True)
            if latest:
                self.button("Resume last game", (230, 348, 210, 46), self.resume)
            self.text("Recent matches", 230, 445)
            if not games:
                self.text("No completed matches yet.", 230, 485)
            for i, game in enumerate(games):
                self.text(f"{game['completed_at']}   {game['mode']}   {game['result']}", 230, 485 + 28 * i)
            self.text(f"Games {sum(counts.values())}   White {counts['1-0']}   "
                      f"Black {counts['0-1']}   Draws {counts['1/2-1/2']}",
                      230, 410, GREEN)
        elif self.page == "Play":
            self.text("New game", 230, 38, big=True)
            choices = (("Mode", self.modes[self.mode], "mode", len(self.modes)),
                       ("Difficulty", list(LEVELS)[self.level], "level", len(LEVELS)),
                       ("Time control", self.times[self.time][0], "time", len(self.times)),
                       ("Your color", ("White", "Black")[self.color], "color", 2))
            for i, (title, value, field, count) in enumerate(choices):
                y = 145 + 85 * i
                self.text(title, 230, y)
                self.button(value + "  ›", (230, y + 29, 360, 46),
                            lambda f=field, n=count: setattr(self, f, (getattr(self, f) + 1) % n))
            self.text("5+3 = five minutes plus three seconds after each move.", 230, 525)
            self.button("Start game", (230, 565, 220, 50), self.start, True)
        elif self.page == "Game" and self.session:
            self.draw_game()
        elif self.page == "History":
            self.text("Match history", 230, 38, big=True)
            if self.history_cache is None:
                self.history_cache = self.storage.recent_games(15)
            games = self.history_cache
            if not games:
                self.text("No completed games yet.", 230, 110)
            for i, game in enumerate(games):
                self.text(f"{game['completed_at']}   {game['mode']}   {game['result']}   {game['termination']}",
                          230, 110 + 35 * i)
        if self.notice:
            self.text(self.notice, 205, h - 32, GREEN)
        pygame.display.flip()

    def run(self):
        try:
            running = True
            while running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.VIDEORESIZE:
                        self.window = pygame.display.set_mode((max(900, event.w), max(650, event.h)), pygame.RESIZABLE)
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.selected = self.promotion = None
                        elif event.key == pygame.K_F11:
                            pygame.display.toggle_fullscreen()
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        clicked = False
                        for rect, action in reversed(self.buttons[-4:] if self.promotion else self.buttons):
                            if rect.collidepoint(event.pos):
                                action()
                                clicked = True
                                break
                        if not clicked and self.page == "Game" and not self.promotion:
                            self.click_board(event.pos)
                self.update()
                self.draw()
                self.frame_clock.tick(60)
        finally:
            if self.session and not self.session.game.is_game_over:
                self.storage.save_session(self.session)
            self.engine.close()
            self.storage.close()
            pygame.quit()
