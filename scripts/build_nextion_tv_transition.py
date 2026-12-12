from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "nextion-assets" / "transition-native"
OUT.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT = 800, 480
random.seed(1993)


def static_frame(strength: float, line_y: int | None = None) -> Image.Image:
    noise = Image.frombytes("L", (WIDTH, HEIGHT), random.randbytes(WIDTH * HEIGHT))
    noise = ImageEnhance.Contrast(noise).enhance(1.7)
    base = Image.blend(Image.new("L", (WIDTH, HEIGHT), 8), noise, strength).convert("RGB")
    draw = ImageDraw.Draw(base, "RGBA")
    for y in range(0, HEIGHT, 4):
        draw.rectangle((0, y, WIDTH, y + 1), fill=(0, 0, 0, 105))
    if line_y is not None:
        draw.rectangle((0, line_y - 5, WIDTH, line_y + 5), fill=(255, 255, 255, 190))
        draw.rectangle((0, line_y + 6, WIDTH, line_y + 14), fill=(0, 0, 0, 180))
    return base


frames: list[Image.Image] = [
    static_frame(0.82, 96),
    static_frame(0.95, 315),
    static_frame(0.72, 224),
]

# CRT image collapses vertically into a bright horizontal line.
for visible_height in (210, 62):
    frame = Image.new("RGB", (WIDTH, HEIGHT), "#030303")
    strip = static_frame(0.7).resize((WIDTH, visible_height), Image.Resampling.BILINEAR)
    frame.paste(strip, (0, (HEIGHT - visible_height) // 2))
    draw = ImageDraw.Draw(frame, "RGBA")
    top = (HEIGHT - visible_height) // 2
    draw.line((0, top, WIDTH, top), fill=(255, 255, 255, 150), width=3)
    draw.line((0, top + visible_height, WIDTH, top + visible_height), fill=(255, 255, 255, 150), width=3)
    frames.append(frame)

line = Image.new("RGB", (WIDTH, HEIGHT), "black")
line_draw = ImageDraw.Draw(line, "RGBA")
line_draw.rectangle((70, 236, 730, 244), fill=(255, 255, 255, 245))
line_draw.rectangle((150, 232, 650, 248), fill=(255, 255, 255, 75))
frames.append(line.filter(ImageFilter.GaussianBlur(2.2)))

dot = Image.new("RGB", (WIDTH, HEIGHT), "black")
dot_draw = ImageDraw.Draw(dot, "RGBA")
dot_draw.ellipse((375, 215, 425, 265), fill=(255, 255, 255, 230))
dot_draw.ellipse((365, 205, 435, 275), outline=(255, 255, 255, 70), width=8)
frames.append(dot.filter(ImageFilter.GaussianBlur(3.2)))

frames.append(Image.new("RGB", (WIDTH, HEIGHT), "black"))

for index, frame in enumerate(frames, start=1):
    frame.save(OUT / f"tv-{index:02d}.jpg", quality=70, optimize=True)

print(f"Created {len(frames)} native TV frames in {OUT}")
