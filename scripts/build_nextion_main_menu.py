from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "nextion-assets"
OUT = ASSETS / "main-menu"
OUT.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT = 800, 480
CARD_W, CARD_H = 252, 190

FONT_BOLD = Path(r"C:\Windows\Fonts\bahnschrift.ttf")
FONT_REGULAR = Path(r"C:\Windows\Fonts\segoeui.ttf")
FONT_DISPLAY = Path(r"C:\Windows\Fonts\impact.ttf")
FONT_DESCRIPTION = Path(r"C:\Windows\Fonts\Candarab.ttf")

INK = "#101617"
YELLOW = "#ffc934"
RED = "#c71f2f"
BLUE = "#42b4df"
GOLD = "#efb744"
LIGHT_TEXT = "#ded8cf"

CARDS = [
    {
        "slug": "elderflower-granita",
        "image": "01-elderflower-granita.jpg",
        "name": "ELDERFLOWER GRANITA",
        "price": "$22.00",
        "description": "Elderflower  /  Jasmine  /  Rose",
        "xy": (10, 76),
        "accent": BLUE,
    },
    {
        "slug": "sugarcane-rum",
        "image": "02-sugarcane-rum.jpg",
        "name": "SUGARCANE & RUM",
        "price": "$18.00",
        "description": "Aged Rum  /  Sugarcane  /  Lime",
        "xy": (274, 76),
        "accent": RED,
    },
    {
        "slug": "oscar-juice",
        "image": "03-oscar-juice.jpg",
        "name": "OSCAR JUICE",
        "price": "$17.00",
        "description": "Cristalino  /  Ginger  /  Saline",
        "xy": (538, 76),
        "accent": YELLOW,
    },
    {
        "slug": "honey-lemon-verbana",
        "image": "04-honey-lemon-verbana.jpg",
        "name": "HONEY LEMON VERBANA",
        "price": "$19.99",
        "description": "Lemon Verbena  /  Honey  /  Lime",
        "xy": (10, 278),
        "accent": BLUE,
    },
    {
        "slug": "coppa-del-nonno",
        "image": "05-coppa-del-nonno.jpg",
        "name": "COPPA DEL NONNO",
        "price": "$24.00",
        "description": "Espresso  /  Alpine Bitters",
        "xy": (274, 278),
        "accent": RED,
    },
    {
        "slug": "operation-space-monkey",
        "image": "06-operation-space-monkey.jpg",
        "name": "OPERATION SPACE MONKEY",
        "price": "$20.00",
        "description": "Scotch  /  Mamey  /  Coconut",
        "xy": (538, 278),
        "accent": YELLOW,
    },
]


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: int) -> ImageFont.FreeTypeFont:
    for size in range(18, 11, -1):
        candidate = font(FONT_DISPLAY, size)
        if draw.textbbox((0, 0), text, font=candidate)[2] <= max_width:
            return candidate
    return font(FONT_DISPLAY, 12)


def trim_text(draw: ImageDraw.ImageDraw, text: str, font_obj, max_width: int) -> str:
    if draw.textbbox((0, 0), text, font=font_obj)[2] <= max_width:
        return text
    value = text
    while value and draw.textbbox((0, 0), value + "...", font=font_obj)[2] > max_width:
        value = value[:-1]
    return value.rstrip() + "..."


def add_vertical_gradient(card: Image.Image) -> None:
    overlay = Image.new("RGBA", card.size, (0, 0, 0, 0))
    pixels = overlay.load()
    start = 72
    for y in range(start, CARD_H):
        alpha = int(65 + (y - start) / (CARD_H - start) * 180)
        for x in range(CARD_W):
            pixels[x, y] = (16, 22, 23, min(alpha, 245))
    card.alpha_composite(overlay)


def build_card(item: dict) -> Image.Image:
    image = Image.open(ASSETS / "detail" / item["image"]).convert("RGB")
    source_ratio = image.width / image.height
    target_ratio = CARD_W / CARD_H
    if source_ratio > target_ratio:
        crop_width = int(image.height * target_ratio)
        left = (image.width - crop_width) // 2
        image = image.crop((left, 0, left + crop_width, image.height))
    else:
        crop_height = int(image.width / target_ratio)
        top = (image.height - crop_height) // 2
        image = image.crop((0, top, image.width, top + crop_height))
    image = image.resize((CARD_W, CARD_H), Image.Resampling.LANCZOS).convert("RGBA")
    add_vertical_gradient(image)
    draw = ImageDraw.Draw(image)

    # Memphis-style black frame with a colored bottom/right accent.
    draw.rectangle((0, 0, CARD_W - 1, CARD_H - 1), outline=item["accent"], width=5)
    draw.rectangle((0, 0, CARD_W - 6, CARD_H - 6), outline=INK, width=3)

    price_font = font(FONT_BOLD, 12)
    price_box = (8, 99, 65, 120)
    draw.rectangle((11, 102, 68, 123), fill=RED)
    draw.rectangle(price_box, fill=YELLOW, outline=INK, width=2)
    price_width = draw.textbbox((0, 0), item["price"], font=price_font)[2]
    draw.text((8 + (57 - price_width) / 2, 103), item["price"], font=price_font, fill=INK)

    name_font = fit_font(draw, item["name"], 232)
    draw.text((10, 124), item["name"], font=name_font, fill=GOLD, stroke_width=1, stroke_fill="#5a3c0c")

    description_font = font(FONT_DESCRIPTION, 12)
    description = trim_text(draw, item["description"], description_font, 232)
    draw.text((10, 151), description, font=description_font, fill="#f1eee8")
    discover_font = font(FONT_BOLD, 9)
    draw.text((10, 173), "TAP TO DISCOVER  >", font=discover_font, fill=YELLOW)
    return image


base = Image.open(ASSETS / "branding" / "memphis-background.jpg").convert("RGB")
canvas = base.convert("RGBA")

# Memphis header details from the web version. They are baked into the image so
# the native HMI needs no extra components.
header = ImageDraw.Draw(canvas)
small_bold = font(FONT_BOLD, 10)
header.text(
    (18, 14),
    "COCKTAILS  •  GOOD TIMES  •  RIGHT NOW",
    font=small_bold,
    fill="#c98927",
)
header.ellipse((28, 40, 46, 58), fill=BLUE, outline=INK, width=4)
header.arc((67, 37, 116, 86), 185, 355, fill=RED, width=8)

# Yellow triangle with a black offset.
header.polygon(((681, 14), (703, 14), (698, 36)), fill=INK)
header.polygon(((677, 10), (699, 10), (694, 32)), fill=YELLOW)

# Cyan star tile with its red drop shadow.
header.rectangle((750, 14, 788, 52), fill=RED)
header.rectangle((744, 8, 782, 46), fill=BLUE, outline=INK, width=4)
cx, cy, outer, inner = 763, 27, 12, 5
points = []
import math
for index in range(10):
    radius = outer if index % 2 == 0 else inner
    angle = -math.pi / 2 + index * math.pi / 5
    points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
header.polygon(points, fill=INK)

# Compact stacked logo and three-color divider copied from the web layout.
logo = Image.open(ASSETS / "branding" / "right-hand-logo.png").convert("RGBA")
logo.thumbnail((90, 60), Image.Resampling.LANCZOS)
canvas.alpha_composite(logo, ((WIDTH - logo.width) // 2, 2))
divider = ImageDraw.Draw(canvas)
divider.rectangle((0, 63, 264, 68), fill=YELLOW)
divider.rectangle((265, 63, 534, 68), fill=RED)
divider.rectangle((535, 63, 799, 68), fill=BLUE)
divider.rectangle((0, 69, 799, 72), fill=INK)

for item in CARDS:
    card = build_card(item)
    x, y = item["xy"]
    canvas.alpha_composite(card, (x, y))

    # Normal and pressed button pictures. Place an image-mode Button over each
    # baked card using these files for pic and pic2.
    card.convert("RGB").save(OUT / f"{item['slug']}-normal.jpg", quality=94, optimize=True)
    pressed = ImageEnhance.Brightness(card.convert("RGB")).enhance(1.12).convert("RGBA")
    press_draw = ImageDraw.Draw(pressed)
    press_draw.rectangle((2, 2, CARD_W - 3, CARD_H - 3), outline=YELLOW, width=6)
    pressed.convert("RGB").save(
        OUT / f"{item['slug']}-pressed.jpg", quality=94, optimize=True
    )

canvas.convert("RGB").save(OUT / "main-menu-complete.jpg", quality=94, optimize=True)
print(OUT / "main-menu-complete.jpg")
