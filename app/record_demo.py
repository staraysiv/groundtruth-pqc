"""Records docs/demo.gif: each app screen captured by headless Chrome, captioned and cross-faded.

    python3 -m app --no-browser &      # the app must be running
    python3 app/record_demo.py         # needs Google Chrome (or Chromium) and Pillow

Only for refreshing the README's demo; the app itself needs neither.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:8765/"
SCENES = [
    ("#/", "1  Start it with  python3 -m app : the overview ranks 13 scanners by language"),
    ("#/board/java", "2  Click a language for its full leaderboard"),
    ("#/cases/c?q=mlkem", "3  Cases: filter the 296 test programs, here ML-KEM in C"),
    ("#/case/java/d21_bc_ed25519?s=cbomkit", "4  Open a case: highlighted lines are the answer key, tags are what a scanner reported"),
    ("#/case/java/d21_bc_ed25519?s=codeql", "5  Switch scanners to compare: CodeQL misses this Bouncy Castle Ed25519"),
    ("#/score", "6  Score your own scanner: drop its CycloneDX CBOM or SARIF file"),
    ("#/score/sample", "7  Get precision, recall, F1 and its leaderboard rank, case by case"),
]
SIZE, OUT_W, HOLD_S, FADE_FRAMES, FPS = (1280, 800), 960, 3.2, 3, 10
CHROME = [shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser")] + \
         ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def font(size):
    for f in ("/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/segoeui.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def capture(chrome, tmp):
    shots = []
    for i, (frag, _) in enumerate(SCENES):
        out = tmp / f"{i}.png"
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        "--blink-settings=preferredColorScheme=1",  # light theme, whatever the machine uses
                        f"--user-data-dir={tmp / 'profile'}", f"--window-size={SIZE[0]},{SIZE[1]}",
                        "--virtual-time-budget=4000", f"--screenshot={out}", URL + frag],
                       check=True, capture_output=True)
        shots.append(Image.open(out).convert("RGB"))
    return shots


def caption(img, text):
    img = img.copy()
    d = ImageDraw.Draw(img, "RGBA")
    h = 58
    d.rectangle([0, img.height - h, img.width, img.height], fill=(20, 24, 40, 235))
    d.text((28, img.height - h / 2), text, font=font(24), fill=(255, 255, 255), anchor="lm")
    return img.resize((OUT_W, round(img.height * OUT_W / img.width)), Image.LANCZOS)


def main():
    chrome = next((c for c in CHROME if c and Path(c).exists()), None)
    if not chrome:
        sys.exit("needs Google Chrome or Chromium")
    with tempfile.TemporaryDirectory() as t:
        frames = [caption(img, text) for img, (_, text) in zip(capture(chrome, Path(t)), SCENES)]
    seq, durations = [], []
    for i, f in enumerate(frames):
        seq.append(f)
        durations.append(int(HOLD_S * 1000))
        nxt = frames[(i + 1) % len(frames)]
        for k in range(1, FADE_FRAMES + 1):
            seq.append(Image.blend(f, nxt, k / (FADE_FRAMES + 1)))
            durations.append(1000 // FPS)
    pal = [s.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for s in seq]
    out = ROOT / "docs" / "demo.gif"
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True, disposal=1)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, {len(seq)} frames)")


if __name__ == "__main__":
    main()
