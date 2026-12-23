"""Make the release download, dist/MagicalPopn-Builder.zip: the packaged Builder.exe, the compiler
and a short README. The game's updater expects this name and the MagicalPopn-Builder folder in it.

    pip install pyinstaller
    python tools/package.py

Needs the `toolchain` folder (llvm-mingw) in the repository root. Only the parts that build 64-bit
Windows programs from C go into the download.
"""
import fnmatch
import pathlib
import shutil
import subprocess
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST, NAME = ROOT / "dist", "MagicalPopn-Builder"
README = """Magical Pop'n Builder
=====================

Drag your Magical Pop'n ROM onto Builder.exe (or onto its window).
About a minute and a half later the game is ready in this same folder (MagicalPopn.exe): press Play.
To put it somewhere else, choose another folder under "Install to" first.

Nothing to install. No game data is included; the game is built from your own ROM.
The toolchain folder is the C compiler the builder uses (llvm-mingw, see toolchain/LICENSE.TXT).

https://github.com/looking-glassinsects/MagicalPopnRecomp
"""
GAME_DATA = (".sfc", ".smc", ".swc", ".fig", ".srm", ".state")
TOOLS = ("clang.exe", "clang-[0-9]*.exe", "ld.lld.exe", "llvm-ar.exe", "llvm-windres.exe", "llvm-rc.exe", "llvm-cvtres.exe",
         "llvm-wrapper.exe", "clang-target-wrapper.exe", "x86_64-w64-mingw32-clang.exe", "x86_64-w64-mingw32-windres.exe",
         "libLLVM*.dll", "libclang-cpp.dll", "libc++.dll", "libunwind.dll", "libwinpthread-1.dll", "libffi*.dll", "*.cfg")


def wanted(p):
    """Is this toolchain file (a path relative to the toolchain folder) needed to build the game?"""
    top = p.parts[0]
    if len(p.parts) == 1:
        return True                                          # the licence
    if top == "bin":
        return any(fnmatch.fnmatch(p.name, w) for w in TOOLS) and not p.name.startswith(("aarch64", "arm", "i686"))
    if top == "include":
        return p.parts[1] != "c++"
    if top == "lib":
        return p.parts[1] == "clang" and ("lib" not in p.parts[3:4] or p.name == "libclang_rt.builtins-x86_64.a")
    return top == "x86_64-w64-mingw32" and p.parts[1] != "bin"


def copy_toolchain(src, dest):
    for f in src.rglob("*"):
        rel = f.relative_to(src)
        if f.is_file() and wanted(rel):
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest / rel)


def main():
    if not (ROOT / "toolchain" / "bin" / "x86_64-w64-mingw32-clang.exe").exists():
        sys.exit("The toolchain folder is missing.")
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--distpath", str(DIST),
                    "--workpath", str(DIST / "work"), str(ROOT / "builder" / "Builder.spec")], check=True, cwd=ROOT)
    shutil.rmtree(DIST / "work")
    folder = DIST / NAME
    copy_toolchain(ROOT / "toolchain", folder / "toolchain")
    (folder / "README.txt").write_text(README, encoding="utf-8")
    files = sorted(f for f in folder.rglob("*") if f.is_file())
    bad = [f for f in files if f.suffix.lower() in GAME_DATA]
    if bad:
        sys.exit(f"Game data must not be released: {bad}")
    out = DIST / f"{NAME}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            z.write(f, f"{NAME}/{f.relative_to(folder).as_posix()}")
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB, {len(files)} files")


if __name__ == "__main__":
    main()
