# Packaging guide

Install PyInstaller in the virtual environment, then run `.venv/bin/python -m PyInstaller packaging/chessgame.spec`. Run `dist/ChessGame/ChessGame` from outside the source tree to smoke test the bundle. The user-level installer is `bash scripts/install-user.sh`. No root privilege is needed. The source-level spec is also usable on Windows, but a Windows executable must be built on Windows. No standalone build is claimed until completed and tested.

The current piece assets have unknown redistribution rights and must be replaced or licensed before public distribution. The spec does not bundle Stockfish; a system installation or a user-selected executable is needed for UCI play.
