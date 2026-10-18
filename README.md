# Chess Game

## Project Overview

The **Chess Game** is an individual Software Engineering project developed as part of the Fall 2026 course. The purpose of this project is to develop a desktop chess application that allows players to play chess through a user-friendly interface while strictly adhering to standard chess rules.

The project emphasizes software engineering principles: modular architecture, separation of concerns (Model-View-Controller pattern), comprehensive automated testing, and incremental delivery.

---

## Prototype Milestone Checklist

- [x] Python virtual environment and dependencies set up
- [x] Desktop window opens and closes cleanly
- [x] 8×8 chessboard displays correctly
- [x] All 32 pieces appear in the correct starting positions
- [x] Mouse selection works
- [x] A legal move updates the board
- [x] README includes actual setup instructions

---

## Planned Features & Progress

- [x] Display a standard 8×8 chessboard with rank/file coordinates.
- [x] Display recognizable vector-rendered White and Black chess pieces.
- [x] Support Human vs Human gameplay (local pass-and-play).
- [x] Validate piece movements according to chess rules via `python-chess`.
- [x] Manage turns correctly (White first, alternating turns).
- [x] Highlight selected square, legal move hints (dots for moves, rings for captures), and last move.
- [x] Detect check, checkmate, stalemate, and draw conditions.
- [x] Display real-time game status and turn indicators.
- [x] Provide a Restart / New Game button and keyboard shortcut.
- [ ] Interactive pawn promotion piece selection dialog (Stage 3).
- [ ] Human vs Computer mode (Stage 4).
- [x] Automated test suite verifying rules and game states with `pytest`.

---

## Technologies Used

- **Programming Language:** Python 3 (Python 3.10 through 3.14+)
- **Desktop Graphical Interface:** [Pygame Community Edition (`pygame-ce`)](https://pyga.me/)
- **Chess Rules Engine:** [`python-chess`](https://python-chess.readthedocs.io/)
- **Testing Framework:** [`pytest`](https://docs.pytest.org/)
- **Version Control:** Git and GitHub

---

## Project Structure

```text
Chess-Game-SE-Project/
├── README.md               # Project documentation and setup guide
├── requirements.txt         # Pinned dependencies
├── .gitignore               # Excludes .venv, __pycache__, and temporary files
├── src/
│   ├── __init__.py          # Package initializer
│   ├── main.py              # Application entry point and event loop
│   ├── game.py              # ChessGame controller & rules logic (headless & testable)
│   ├── board_renderer.py    # Pygame rendering (board, pieces, highlights, UI panel)
│   └── assets/
│       └── pieces/          # 12 high-resolution Staunton piece PNG assets
├── tests/
│   ├── __init__.py
│   └── test_chess_rules.py  # Automated pytest suite for moves, check, checkmate, resets
└── docs/                    # Course deliverables (D1, D2, requirements, architecture)
```

---

## Getting Started

### Prerequisites

- Python 3.10 or newer (tested and verified on Python 3.14).
- Pip package manager.

### Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/ahmad-pervaiz/Chess-Game-SE-Project.git
   ```

2. **Navigate into the project directory:**

   ```bash
   cd "Chess-Game SE Project"
   ```

3. **Create and activate a virtual environment:**

   On Linux / macOS:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows:
   ```cmd
   python -m venv .venv
   .venv\Scripts\activate
   ```

4. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

---

## Running the Application

To launch the desktop chess game:

```bash
python -m src.main
```

### Controls

- **Left Mouse Click:** Select a piece, choose a destination square, or click "New Game".
- **Escape (`Esc`):** Deselect the currently selected piece.
- **R Key (`r`):** Instantly restart the match from the starting position.

---

## Running Automated Tests

Run the full automated test suite with `pytest`:

```bash
pytest tests/ -v
```

All 7 core rule and interaction tests run headlessly in under 0.2 seconds.

---

## Author

**Ahmad Pervaiz**  
Software Engineering Student  
**Course:** Software Engineering — Fall 2026  
**Project:** Chess Game (Individual Project)
