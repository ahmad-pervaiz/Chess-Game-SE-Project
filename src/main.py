"""
Main entry point for Chess Game desktop application.

Handles Pygame initialization, the main event loop, and clean exit.
"""

import sys
import pygame
from src.game import ChessGame
from src.board_renderer import BoardRenderer


def main() -> None:
    """Initialize Pygame, instantiate game controller and renderer, and run main loop."""
    pygame.init()
    pygame.display.set_caption("Chess Game — SE Fall 2026")

    # Dimensions defined in renderer: 640x720
    screen = pygame.display.set_mode(
        (BoardRenderer.WINDOW_WIDTH, BoardRenderer.WINDOW_HEIGHT)
    )
    clock = pygame.time.Clock()

    game = ChessGame()
    renderer = BoardRenderer()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left mouse button
                    x, y = event.pos

                    # Check restart button
                    if renderer.is_restart_clicked(x, y):
                        game.reset()
                        continue

                    # Check chessboard square
                    square = renderer.pixel_to_square(x, y)
                    if square is not None:
                        game.select_square(square)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    # Quick keyboard shortcut to restart match
                    game.reset()
                elif event.key == pygame.K_ESCAPE:
                    # Deselect piece on Escape
                    game.selected_square = None

        # Render application view
        renderer.draw(screen, game)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
