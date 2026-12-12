from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "nextion-assets"
OUT = ASSETS / "detail-pages"
BUTTONS = OUT / "buttons"
OUT.mkdir(parents=True, exist_ok=True)
BUTTONS.mkdir(parents=True, exist_ok=True)

FONT_DISPLAY = Path(r"C:\Windows\Fonts\impact.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\bahnschrift.ttf")
FONT_BODY = Path(r"C:\Windows\Fonts\Candara.ttf")
FONT_BODY_BOLD = Path(r"C:\Windows\Fonts\Candarab.ttf")

INK = "#101617"
CREAM = "#f3f0df"
YELLOW = "#ffc934"
RED = "#c71f2f"
BLUE = "#42b4df"
GOLD = "#c98927"

DRINKS = [
    {
        "slug": "01-elderflower-granita",
        "name": "ELDERFLOWER GRANITA",
        "price": "$22.00",
        "description": "Cartron Sureau elderflower, Admari jasmine dragon pearls, and liquid nitrogen.",
    },
    {
        "slug": "02-sugarcane-rum",
        "name": "SUGARCANE & RUM",
        "price": "$18.00",
        "description": "Ron del Barrilito 3 Stars, freshly squeezed sugarcane juice, and lime.",
    },
    {
        "slug": "03-oscar-juice",
        "name": "OSCAR JUICE",
        "price": "$17.00",
        "description": "Milagro Cristalino, scrap ferment, ginger falernum, and saline.",
    },
    {
        "slug": "04-honey-lemon-verbana",
        "name": "HONEY LEMON VERBANA",
        "price": "$19.99",
        "description": "Gin Mare Capri, Paradise Farm lemon verbena, local honey, lime, cream-cheese-stuffed graham cracker, and cheesecake caviar.",
        "flubber": True,
    },
    {
        "slug": "05-coppa-del-nonno",
        "name": "COPPA DEL NONNO",
        "price": "$24.00",
        "description": "Cynar, Braulio, espresso, Estate 94 coffee, whole milk, sea salt, and liquid nitrogen.",
    },
    {
        "slug": "06-operation-space-monkey",
        "name": "OPERATION SPACE MONKEY",
        "price": "$20.00",
        "description": "Monkey Shoulder Scotch, mamey, Admari Miami chai, coconut milk, citrus, and mamey astronaut ice cream.",
    },
    {
        "slug": "07-flubber-friend",
        "name": "ADD FLUBBER FRIEND",
        "price": "$19.99",
        "description": "Add a glowing Flubber Friend to the experience. Limited availability.",
    },
]


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def wrap(draw: ImageDraw.ImageDraw, text: str, font_obj, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=font_obj)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_title(draw: ImageDraw.ImageDraw, text: str) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    for size in range(45, 27, -1):
        title_font = font(FONT_DISPLAY, size)
        lines = wrap(draw, text, title_font, 330)
        if len(lines) <= 3 and len(lines) * (size + 1) <= 116:
            return title_font, lines
    title_font = font(FONT_DISPLAY, 27)
    return title_font, wrap(draw, text, title_font, 330)


def draw_button(size: tuple[int, int], text: str, fill: str, text_fill: str) -> Image.Image:
    image = Image.new("RGB", size, fill)
    draw = ImageDraw.Draw(image)
    draw.rectangle((1, 1, size[0] - 2, size[1] - 2), outline=INK, width=3)
    button_font = font(FONT_BOLD, 14)
    bbox = draw.textbbox((0, 0), text, font=button_font)
    x = (size[0] - (bbox[2] - bbox[0])) / 2
    y = (size[1] - (bbox[3] - bbox[1])) / 2 - bbox[1]
    draw.text((x, y), text, font=button_font, fill=text_fill)
    return image


back_normal = draw_button((112, 40), "<  BACK", YELLOW, INK)
back_pressed = draw_button((112, 40), "<  BACK", RED, "white")
menu_normal = draw_button((154, 38), "BACK TO MENU", RED, "white")
menu_pressed = draw_button((154, 38), "BACK TO MENU", YELLOW, INK)
flubber_normal = draw_button((178, 38), "ADD FLUBBER", BLUE, INK)
flubber_pressed = draw_button((178, 38), "ADD FLUBBER", YELLOW, INK)

for name, image in {
    "back-normal.jpg": back_normal,
    "back-pressed.jpg": back_pressed,
    "menu-normal.jpg": menu_normal,
    "menu-pressed.jpg": menu_pressed,
    "flubber-normal.jpg": flubber_normal,
    "flubber-pressed.jpg": flubber_pressed,
}.items():
    image.save(BUTTONS / name, quality=95, optimize=True)


for drink in DRINKS:
    photo = Image.open(ASSETS / "detail" / f"{drink['slug']}.jpg").convert("RGB")
    if drink["slug"] == "05-coppa-del-nonno":
        photo_size = (560, 336)
        photo_position = (240, 72)
    else:
        photo_size = (720, 432)
        photo_position = (80, 24)
    photo = photo.resize(photo_size, Image.Resampling.LANCZOS)
    photo = ImageEnhance.Contrast(photo).enhance(1.04).convert("RGBA")

    # Scale the complete photograph to 90% and anchor it to the right. This
    # keeps every glass, garnish, and special prop clear of the information
    # panel instead of hiding part of the product beneath it.
    canvas = Image.new("RGBA", (800, 480), "#090d0f")
    canvas.alpha_composite(photo, photo_position)
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Darken only the far left behind the cream panel and preserve the drink.
    draw.rectangle((0, 0, 445, 480), fill=(5, 9, 12, 82))

    # Memphis panel shadow and body.
    draw.rectangle((39, 49, 439, 461), fill=BLUE)
    draw.rectangle((30, 40, 430, 452), fill=CREAM, outline=INK, width=5)
    draw.rectangle((30, 40, 430, 47), fill=YELLOW)
    draw.rectangle((164, 40, 297, 47), fill=RED)
    draw.rectangle((298, 40, 430, 47), fill=BLUE)

    # Red Memphis dot.
    draw.ellipse((376, 66, 414, 104), fill=RED, outline=INK, width=5)

    eyebrow_font = font(FONT_BOLD, 12)
    draw.text((55, 70), "RIGHT HAND FAVORITE", font=eyebrow_font, fill=GOLD)

    title_font, title_lines = fit_title(draw, drink["name"])
    title_y = 96
    line_height = title_font.size + 1
    for line in title_lines:
        draw.text((55, title_y), line, font=title_font, fill=GOLD)
        title_y += line_height

    price_y = title_y + 7
    price_font = font(FONT_BOLD, 24)
    draw.text((55, price_y), drink["price"], font=price_font, fill=RED)
    draw.rectangle((55, price_y + 39, 155, price_y + 44), fill=YELLOW, outline=INK, width=2)

    body_y = price_y + 58
    body_font = font(FONT_BODY_BOLD, 17)
    body_lines = wrap(draw, drink["description"], body_font, 330)
    if body_y + len(body_lines) * 23 > 392:
        body_font = font(FONT_BODY, 15)
        body_lines = wrap(draw, drink["description"], body_font, 330)
        body_line_height = 20
    else:
        body_line_height = 23
    for line in body_lines:
        draw.text((55, body_y), line, font=body_font, fill="#343b3c")
        body_y += body_line_height

    # Buttons are baked into the page and covered by matching image-mode buttons.
    canvas.alpha_composite(menu_normal.convert("RGBA"), (55, 402))
    if drink.get("flubber"):
        canvas.alpha_composite(flubber_normal.convert("RGBA"), (222, 402))
    canvas.alpha_composite(back_normal.convert("RGBA"), (18, 13))

    canvas.convert("RGB").save(
        OUT / f"{drink['slug']}-page.jpg", quality=94, optimize=True
    )

print(f"Created {len(DRINKS)} detail page backgrounds in {OUT}")
