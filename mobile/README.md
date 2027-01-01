# Chess Game — Android build

This folder contains the mobile version of the chess game. It is a Kivy
application that reuses the same rule engine (`python-chess`) as the desktop
build, so every rule of standard chess is enforced: legal piece moves,
castling, en passant, pawn promotion, check, checkmate, stalemate, the
fifty-move rule, threefold repetition and insufficient material.

The source is designed to be packaged into a real `.apk` using **Buildozer**
and `python-for-android`.

## Screenshots

| Home / new game | Bishop selected on f1 |
| --- | --- |
| ![Home](docs/screenshots/home.png) | ![Selected piece with legal moves](docs/screenshots/selected.png) |

Captured from the Kivy app running at 420×780 on desktop (same code path
as the packaged APK).

## Files

| File              | Purpose                                                   |
| ----------------- | ---------------------------------------------------------- |
| `main.py`         | Kivy app entry point (also runs on desktop for testing).  |
| `chess_engine.py` | Self-contained chess controller wrapping `python-chess`.  |
| `buildozer.spec`  | Android packaging configuration.                           |
| `assets/pieces/`  | PNG sprites for the twelve chess pieces.                   |

## Run on desktop (for development)

```bash
# From the project root, with the project venv activated:
pip install kivy chess
python mobile/main.py
```

A 420×780 window opens and you can play a full game against a second
player on the same device.

## Build the APK

Buildozer only runs on Linux (or WSL/Docker on Windows). On Ubuntu:

```bash
# One-time: install Buildozer and its Android toolchain dependencies.
sudo apt-get update
sudo apt-get install -y git zip unzip openjdk-17-jdk python3-pip \
    autoconf libtool pkg-config zlib1g-dev libncurses5-dev \
    libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
pip install --user --upgrade buildozer cython==0.29.36

# Build:
cd mobile
buildozer -v android debug
```

The resulting APK is written to `mobile/bin/chessgame-1.0-arm64-v8a_armeabi-v7a-debug.apk`.

The first build downloads the Android SDK, NDK and all python-for-android
recipes; expect 15–30 minutes. Subsequent builds are incremental and take
~1 minute.

### How the CI build works

The workflow at `.github/workflows/android.yml` mirrors the local build
but runs on a pinned Ubuntu 22.04 runner. Each stage exists for a
specific reason:

1. **Check out the repository** — standard `actions/checkout@v4`.
2. **Set up Python 3.11** — p4a's build scripts run on host Python.
   3.11 matches the image's native tooling and avoids `setuptools`
   regressions from Python 3.12+.
3. **Set up JDK 17** — python-for-android's bootstrap uses Gradle,
   which requires JDK 17 from Android SDK 33+.
4. **Install Buildozer system dependencies** — build tools for libffi,
   openssl, ncurses etc.; `libtool-bin` / `automake` fix the legacy
   libffi autoreconf.
5. **Install Buildozer and Cython** — Buildozer 1.5.0 (1.6.0 ships
   with a broken `build-tools;38.0.0rc2` default); Cython 0.29.37
   (Python recipes still require Cython < 3).
6. **Cache** `~/.buildozer` and `mobile/.buildozer` — NDK, SDK and
   recipe build trees. Warm cache shaves ~20 minutes off re-runs.
7. **Build debug APK** — runs `yes | buildozer -v android debug`.
   Buildozer honours `p4a.branch = v2023.09.16` in the spec so the
   cross-compiled device Python is 3.11.
8. **Locate the built APK** — picks up `mobile/bin/*.apk`.
9. **Upload APK as workflow artifact** — 30-day retention.
10. **Attach APK to the GitHub Release** — on tag pushes only,
    `softprops/action-gh-release@v2` creates the release and attaches
    the APK.

### Install on a device

With USB debugging enabled on the phone and `adb` installed:

```bash
buildozer android deploy run logcat
```

Or copy the `.apk` to the phone and tap it to install (allow installation
from unknown sources).

## UI overview

- **Top bar** — app title and current side to move.
- **Captured-pieces strips** — show the pieces each player has taken.
- **Board** — tap a piece to select it; legal destinations appear as
  green dots and capture targets are ringed in red. The last move is
  highlighted in gold; a king in check glows red.
- **Status bar** — human-readable game state (check, checkmate, draw,
  claim-draw hints, resignation / agreement).
- **Move list** — algebraic notation of every move so far.
- **Controls** — *New* (reset), *Undo*, *Flip* (rotate the board),
  *Draw* (claim or agree to a draw) and *Resign*.

Pawn promotion opens a modal picker (Queen / Rook / Bishop / Knight).
Game-over conditions open a summary modal with a *New Game* button.

## UX details

**Selecting and moving.** Tap a piece of the side to move; its square
lights up in gold. Legal destinations appear as green dots for empty
squares and red rings for captures. Tap a highlighted square to move,
tap the selected piece to deselect, or tap another friendly piece to
change the selection.

**Pawn promotion.** When a pawn reaches the back rank the board freezes
and a modal slides up with four piece images (Queen, Rook, Bishop,
Knight). Tap one to promote and the game continues. There is no
"auto-queen" shortcut — promotion is always explicit.

**Check, draw and resignation.**
- A king in check glows red so the side to move sees the threat
  immediately.
- *Draw* ends the game as agreed when both players are human. If the
  position allows a threefold-repetition or fifty-move claim, the same
  button claims it with the correct termination code.
- *Resign* ends the game for the side to move; the other side wins.

**Game over modal.** Whether the game ends by checkmate, stalemate,
agreement, resignation, or insufficient material, a single modal appears
with the result and a *New Game* button. The current game is preserved
on the board behind the modal until a new game starts.
