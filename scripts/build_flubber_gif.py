from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
background = Image.open(ROOT / "static/flubber-lab-background.png").convert("RGBA")
background = background.resize((960, 640), Image.Resampling.LANCZOS)

sheet = Image.open(ROOT / "tmp/flubber-turntable.png").convert("RGBA")
cell_width = sheet.width // 4
cell_height = sheet.height // 2
views = []
for row in range(2):
    for column in range(4):
        cell = sheet.crop(
            (
                column * cell_width,
                row * cell_height,
                (column + 1) * cell_width,
                (row + 1) * cell_height,
            )
        )
        box = cell.getchannel("A").getbbox()
        character = cell.crop(box)
        character.thumbnail((360, 318), Image.Resampling.LANCZOS)
        character = ImageEnhance.Contrast(character).enhance(1.04)
        views.append(character)

frames_rgb = []
platform_center_x = 600
platform_top_y = 512
for index, character in enumerate(views):
    frame = background.copy()

    # A restrained glow grounds the character without creating a visible gap.
    glow = Image.new("RGBA", frame.size)
    glow_patch = Image.new("RGBA", (260, 36), (70, 255, 60, 45))
    glow_patch = glow_patch.filter(ImageFilter.GaussianBlur(18))
    glow.alpha_composite(
        glow_patch,
        (platform_center_x - glow_patch.width // 2, platform_top_y - 14),
    )
    frame = Image.alpha_composite(frame, glow)

    x = platform_center_x - character.width // 2
    y = platform_top_y - character.height + 2
    frame.alpha_composite(character, (x, y))
    frames_rgb.append(frame.convert("RGB"))

# One stable palette avoids frame-to-frame color flicker and keeps the GIF compact.
palette = frames_rgb[0].quantize(colors=256, method=Image.Quantize.MEDIANCUT)
frames = [
    frame.quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG)
    for frame in frames_rgb
]

output = ROOT / "static/flubber-friend-360-hq.gif"
frames[0].save(
    output,
    save_all=True,
    append_images=frames[1:],
    duration=240,
    loop=0,
    optimize=True,
    disposal=2,
)
print(f"Wrote {output} ({output.stat().st_size} bytes)")
