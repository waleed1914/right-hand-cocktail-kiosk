from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "static"
OUT = ROOT / "nextion-assets" / "branding"
OUT.mkdir(parents=True, exist_ok=True)


def cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    return ImageOps.fit(image, size, method=Image.Resampling.LANCZOS)


# Bake the web page's pale Memphis treatment into the bitmap. Nextion has no
# browser blend modes, so the final colors must already be in the image.
pattern = Image.open(STATIC / "memphis-pattern-mirrored.webp").convert("L")
pattern = cover(pattern, (800, 480))
background = ImageOps.colorize(
    pattern,
    black="#d7d9d1",
    white="#fbfbf8",
).convert("RGB")
background.save(OUT / "memphis-background.jpg", quality=91, optimize=True)

# Preserve the supplied logo exactly and keep a transparent PNG master.
logo = Image.open(STATIC / "right-hand-client-logo-transparent.png").convert("RGBA")
logo = logo.crop(logo.getbbox())
logo.thumbnail((160, 74), Image.Resampling.LANCZOS)
logo.save(OUT / "right-hand-logo.png", optimize=True)

# Classic/Enhanced Nextion picture components do not reliably render PNG alpha.
# This ready-to-use page background has the logo composited into the matching
# pattern, so no rectangular box can appear around it.
menu_background = background.convert("RGBA")
x = (menu_background.width - logo.width) // 2
y = 3
menu_background.alpha_composite(logo, (x, y))
menu_background.convert("RGB").save(
    OUT / "main-menu-background.jpg", quality=92, optimize=True
)

print(f"Background: {OUT / 'memphis-background.jpg'}")
print(f"Transparent logo: {OUT / 'right-hand-logo.png'}")
print(f"Menu background: {OUT / 'main-menu-background.jpg'}")
