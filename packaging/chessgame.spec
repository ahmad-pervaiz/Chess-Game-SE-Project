# Build on the target operating system: pyinstaller packaging/chessgame.spec
from pathlib import Path

root = Path(SPECPATH).parent
a = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    binaries=[],
    datas=[(str(root / "src" / "assets" / "pieces"), "src/assets/pieces")],
    hiddenimports=["src.desktop", "src.game", "src.session", "src.storage", "src.engine"],
    hookspath=[],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="ChessGame", console=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="ChessGame")
