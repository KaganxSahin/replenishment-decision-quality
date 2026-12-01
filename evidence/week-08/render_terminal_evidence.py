"""Render captured terminal output (cli-run.txt, tests.txt) as PNG evidence.

These are captured real terminal texts rendered as images for the report;
the original text files remain alongside them in evidence/week-08/.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence" / "week-08"
OUT = ROOT / "assets" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)


def render(source, target, title, max_lines=None):
    lines = source.read_text(encoding="utf-8").splitlines()
    if max_lines:
        lines = lines[:max_lines]
    font = ImageFont.truetype("consola.ttf", 20)
    title_font = ImageFont.truetype("consolab.ttf", 24)
    line_h = 28
    width = 1500
    height = 90 + line_h * (len(lines) + 2)
    image = Image.new("RGB", (width, height), "#1E1E1E")
    draw = ImageDraw.Draw(image)
    draw.text((24, 20), title, font=title_font, fill="#4EC9B0")
    y = 70
    for line in lines:
        draw.text((24, y), line[:112], font=font, fill="#D4D4D4")
        y += line_h
    draw.text((24, y + 12), "Captured terminal text rendered as an image; original: evidence/week-08/" + source.name,
              font=font, fill="#808080")
    image.save(target)
    print("Rendered", target.name, f"({len(lines)} lines)")


render(EVIDENCE / "cli-run.txt", OUT / "cli-output.png",
       "python -m src.rdq --seed 42  (real run, 1 December 2026; first 40 lines)", max_lines=40)
render(EVIDENCE / "tests.txt", OUT / "test-results.png",
       "python -m unittest discover -s tests -v  (full real output)", max_lines=0)
