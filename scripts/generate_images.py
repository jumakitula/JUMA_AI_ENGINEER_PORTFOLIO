#!/usr/bin/env python3
"""Generate favicon PNGs and Open Graph preview card matching jumaportfolio-sigma.vercel.app."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

IMG_DIR = Path(__file__).resolve().parent.parent / "assets" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = (18, 37, 74)
BG = (238, 242, 247)
AMBER = (199, 122, 10)
AMBER_LIGHT = (245, 180, 77)
MUTED = (76, 91, 122)
LINE = (203, 213, 228)


def font(paths, size):
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


SANS_B = ["/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf"]
SANS_R = ["/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf"]
SERIF_B = ["/usr/share/fonts/liberation-serif-fonts/LiberationSerif-Bold.ttf"]


def make_icon(size: int, name: str) -> None:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=max(3, size // 5), fill=NAVY)
    f = font(SERIF_B, int(size * 0.44))
    bbox = d.textbbox((0, 0), "JK", font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - tw) / 2 - bbox[0], (size - th) / 2 - bbox[1] - size * 0.05), "JK", font=f, fill=BG)
    y = int(size * 0.77)
    d.line([int(size * 0.28), y, int(size * 0.72), y], fill=AMBER_LIGHT, width=max(2, size // 24))
    img.save(IMG_DIR / name, "PNG")


def make_og() -> None:
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 14], fill=NAVY)
    d.rectangle([86, 130, 94, 500], fill=AMBER)
    d.rectangle([42, 42, w - 42, h - 42], outline=LINE, width=2)
    x = 128
    d.text((x, 140), "AI AGENT ENGINEERING  ·  AI SAFETY RESEARCH", font=font(SANS_B, 21), fill=AMBER)
    d.text((x, 198), "Juma Bakari Kitula", font=font(SERIF_B, 72), fill=NAVY)
    d.text((x, 306), "Multi-Agent Systems  |  Multilingual AI Evaluation  |  LangGraph", font=font(SANS_R, 28), fill=MUTED)
    d.line([x, 376, 1080, 376], fill=LINE, width=2)
    d.text((x, 408), "B.Sc. Artificial Intelligence & Data Science · Marwadi University, India", font=font(SANS_R, 24), fill=MUTED)
    d.text((x, 448), "Taiwan Best AI Awards 2026 Finalist · Zenodo DOI 10.5281/zenodo.25863949", font=font(SANS_R, 22), fill=MUTED)
    d.text((x, 518), "jumaportfolio-sigma.vercel.app", font=font(SANS_B, 23), fill=NAVY)
    img.save(IMG_DIR / "og-preview.png", "PNG", optimize=True)


if __name__ == "__main__":
    make_icon(32, "favicon-32.png")
    make_icon(180, "apple-touch-icon.png")
    make_og()
    print("Generated portfolio-matched icons and og-preview.png")
