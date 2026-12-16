"""
Main entry point for Chess Game desktop application.

Handles Pygame initialization, the main event loop, and clean exit.
"""

from .desktop import Desktop


def main() -> None:
    """Run the desktop application."""
    Desktop().run()


if __name__ == "__main__":
    main()
