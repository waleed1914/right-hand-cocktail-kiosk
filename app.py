import os
import secrets
import sqlite3
from decimal import Decimal, InvalidOperation
from pathlib import Path

from flask import (
    Flask, abort, flash, redirect, render_template, request, send_from_directory,
    session, url_for,
)
from PIL import Image, ImageOps
from werkzeug.utils import secure_filename


BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
DB_PATH = INSTANCE_DIR / "cocktails.db"
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_UPLOAD = 12 * 1024 * 1024

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("COCKTAIL_SECRET", secrets.token_hex(24)),
    MAX_CONTENT_LENGTH=MAX_UPLOAD,
)


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    INSTANCE_DIR.mkdir(exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    with get_db() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS cocktails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                short_description TEXT NOT NULL,
                description TEXT NOT NULL,
                image TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        columns = {row[1] for row in db.execute("PRAGMA table_info(cocktails)")}
        if "image_position" not in columns:
            db.execute(
                "ALTER TABLE cocktails ADD COLUMN image_position TEXT NOT NULL "
                "DEFAULT 'center'"
            )
        if "price" not in columns:
            db.execute(
                "ALTER TABLE cocktails ADD COLUMN price TEXT NOT NULL DEFAULT ''"
            )
        db.execute(
            "CREATE TABLE IF NOT EXISTS app_meta "
            "(key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        sample_version = db.execute(
            "SELECT value FROM app_meta WHERE key = 'sample_version'"
        ).fetchone()
        if sample_version is None:
            samples = [
                ("Ruby Ember", "Bright citrus with a silky, bittersweet finish.",
                 "Fresh blood orange, tart cranberry, and an aromatic finish. "
                 "Refreshing, balanced, and elegant.", "cocktail-samples.png", "left"),
                ("Golden Hour", "Warm orange, spice, and a hint of cherry.",
                 "A mellow golden serve layered with orange, subtle baking spice, "
                 "and a rounded cherry note.", "cocktail-samples.png", "center"),
                ("Garden Fizz", "Cool mint, lime, and lively bubbles.",
                 "Fresh mint and zesty lime, finished with sparkling soda for a "
                 "clean, cooling sip.", "cocktail-samples.png", "right"),
                ("Velvet Bramble", "Blackberry, lemon, and a botanical whisper.",
                 "A jewel-toned blackberry martini with bright lemon and fragrant "
                 "botanicals, served smooth and ice cold.", "cocktail-samples-2.png", "left"),
                ("Blush Spritz", "Grapefruit sparkle with a delicate herbal lift.",
                 "Pink grapefruit meets crisp bubbles and gentle garden herbs in "
                 "this light, celebratory spritz.", "cocktail-samples-2.png", "center"),
                ("After Dark", "Silky espresso with deep roasted richness.",
                 "Bold espresso, a touch of sweetness, and a velvety crema make "
                 "this the perfect after-dinner cocktail.", "cocktail-samples-2.png", "right"),
                ("Blue Horizon", "Tropical pineapple with a vivid citrus breeze.",
                 "A bright tropical cooler with pineapple, citrus, and a playful "
                 "ocean-blue finish.", "cocktail-samples-3.png", "left"),
                ("Elderflower Pearl", "Floral, crisp, and beautifully refreshing.",
                 "Delicate elderflower and cucumber in a crystal-clear coupe, "
                 "balanced with a clean citrus edge.", "cocktail-samples-3.png", "center"),
                ("Crimson Sour", "Pomegranate depth beneath a cloud-soft top.",
                 "Tart pomegranate and fresh lemon are shaken to a smooth, foamy "
                 "finish for a bold sweet-sour balance.", "cocktail-samples-3.png", "right"),
            ]
            existing = {
                row[0] for row in db.execute("SELECT name FROM cocktails").fetchall()
            }
            db.executemany(
                "INSERT INTO cocktails (name, short_description, description, "
                "image, image_position) VALUES (?, ?, ?, ?, ?)",
                [sample for sample in samples if sample[0] not in existing],
            )
            db.execute(
                "INSERT INTO app_meta (key, value) VALUES ('sample_version', '2')"
            )
        client_assets = db.execute(
            "SELECT value FROM app_meta WHERE key = 'client_assets_version'"
        ).fetchone()
        if client_assets is None:
            client_cocktails = [
                (
                    "Miami Reserve",
                    "Dark rum, raw sugar, and unapologetic Miami swagger.",
                    "A bold, spirit-forward serve inspired by Miami nights. Rich "
                    "aged rum and toasted sugar open into warm spice, orange oils, "
                    "and a long, confident finish.",
                    "client-miami-reserve.png",
                    "center",
                ),
                (
                    "Green Phantom",
                    "An electric green apparition with a bright citrus soul.",
                    "A playful neon-green cocktail layered with crisp melon, fresh "
                    "lime, and cooling mint. Light bubbles give it an otherworldly "
                    "glow and a clean, refreshing finish.",
                    "client-green-phantom.png",
                    "center",
                ),
            ]
            existing = {
                row[0] for row in db.execute("SELECT name FROM cocktails").fetchall()
            }
            db.executemany(
                "INSERT INTO cocktails (name, short_description, description, "
                "image, image_position) VALUES (?, ?, ?, ?, ?)",
                [item for item in client_cocktails if item[0] not in existing],
            )
            db.execute(
                "INSERT INTO app_meta (key, value) "
                "VALUES ('client_assets_version', '1')"
            )
        official_menu = db.execute(
            "SELECT value FROM app_meta WHERE key = 'official_menu_version'"
        ).fetchone()
        if official_menu is None:
            demo_names = [
                "Ruby Ember", "Golden Hour", "Garden Fizz", "Velvet Bramble",
                "Blush Spritz", "After Dark", "Blue Horizon",
                "Elderflower Pearl", "Crimson Sour", "Miami Reserve",
                "Green Phantom",
            ]
            placeholders = ",".join("?" for _ in demo_names)
            db.execute(
                f"DELETE FROM cocktails WHERE name IN ({placeholders})", demo_names
            )
            drinks = [
                (
                    "Elderflower Granita",
                    "Elderflower, jasmine dragon pearls, and liquid nitrogen.",
                    "Cartron Sureau elderflower, Admari jasmine dragon pearls, "
                    "and liquid nitrogen.", "elderflower-granita-roses-butterfly-pea.png", "center", "22.00",
                ),
                (
                    "Sugarcane & Rum",
                    "Aged Puerto Rican rum, fresh sugarcane, and lime.",
                    "Ron del Barrilito 3 Stars, freshly squeezed sugarcane juice, "
                    "and lime.", "sugarcane-and-rum-v2.png", "center", "18.00",
                ),
                (
                    "Oscar Juice",
                    "Cristalino tequila, fermented scrap, ginger, and saline.",
                    "Milagro Cristalino, scrap ferment, ginger falernum, and saline.",
                    "oscar-juice-pale.png", "center", "17.00",
                ),
                (
                    "Honey Lemon Verbana",
                    "Lemon verbena, local honey, lime, and cheesecake caviar.",
                    "Gin Mare Capri, Paradise Farm lemon verbena, local honey, "
                    "lime, cream-cheese-stuffed graham cracker, and cheesecake "
                    "caviar.", "honey-lemon-verbana-pale.png", "center", "19.99",
                ),
                (
                    "Add Flubber Friend",
                    "A playful glowing companion—limited availability.",
                    "Add a Flubber Friend to the experience. Limited availability.",
                    "flubber-friend-360-slow.gif", "center", "19.99",
                ),
                (
                    "Coppa Del Nonno",
                    "A frozen espresso cocktail with alpine bitters.",
                    "Cynar, Braulio, espresso, Estate 94 coffee, whole milk, sea "
                    "salt, and liquid nitrogen.", "coppa-del-nonno.png", "center", "24.00",
                ),
                (
                    "Operation Space Monkey",
                    "Suitable for an astronaut.",
                    "Monkey Shoulder Scotch, mamey, Admari Miami chai, coconut "
                    "milk, citrus, and mamey astronaut ice cream.",
                    "operation-space-monkey-v4.png", "center", "20.00",
                ),
            ]
            db.executemany(
                "INSERT INTO cocktails (name, short_description, description, "
                "image, image_position, price) VALUES (?, ?, ?, ?, ?, ?)", drinks
            )
            db.execute(
                "INSERT INTO app_meta (key, value) "
                "VALUES ('official_menu_version', '1')"
            )


def admin_required():
    if not session.get("admin"):
        abort(403)


def save_image(upload):
    original = secure_filename(upload.filename or "")
    extension = original.rsplit(".", 1)[-1].lower() if "." in original else ""
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Please choose a JPG, PNG, or WebP image.")

    filename = f"{secrets.token_hex(12)}.webp"
    destination = UPLOAD_DIR / filename
    try:
        image = Image.open(upload.stream)
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        image.save(destination, "WEBP", quality=88, method=6)
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise ValueError("That file is not a valid image.") from exc
    return f"uploads/{filename}"


def validated_fields():
    name = request.form.get("name", "").strip()
    short = request.form.get("short_description", "").strip()
    description = request.form.get("description", "").strip()
    price = request.form.get("price", "").strip().replace("$", "")
    if not all((name, short, description, price)):
        raise ValueError("Please complete every text field.")
    if len(name) > 80 or len(short) > 180 or len(description) > 2000:
        raise ValueError("One of the text fields is too long.")
    try:
        price = f"{Decimal(price):.2f}"
        if Decimal(price) < 0 or Decimal(price) > 9999:
            raise ValueError
    except (InvalidOperation, ValueError):
        raise ValueError("Please enter a valid price.") from None
    return name, short, description, price


@app.route("/")
def index():
    with get_db() as db:
        cocktails = db.execute(
            "SELECT * FROM cocktails "
            "WHERE name != ? "
            "ORDER BY CASE name "
            "WHEN 'Elderflower Granita' THEN 1 "
            "WHEN 'Sugarcane & Rum' THEN 2 "
            "WHEN 'Oscar Juice' THEN 3 "
            "WHEN 'Honey Lemon Verbana' THEN 4 "
            "WHEN 'Coppa Del Nonno' THEN 5 "
            "WHEN 'Operation Space Monkey' THEN 6 "
            "ELSE 999 END, created_at DESC, id DESC",
            ("Add Flubber Friend",),
        ).fetchall()
    return render_template("index.html", cocktails=cocktails)


@app.route("/cocktail/<int:cocktail_id>")
def cocktail_detail(cocktail_id):
    with get_db() as db:
        cocktail = db.execute(
            "SELECT * FROM cocktails WHERE id = ?", (cocktail_id,)
        ).fetchone()
        flubber_friend = None
        if cocktail is not None and cocktail["name"] == "Honey Lemon Verbana":
            flubber_friend = db.execute(
                "SELECT id FROM cocktails WHERE name = ?",
                ("Add Flubber Friend",),
            ).fetchone()
    if cocktail is None:
        abort(404)
    return render_template(
        "detail.html",
        cocktail=cocktail,
        flubber_friend=flubber_friend,
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        expected = os.environ.get("COCKTAIL_ADMIN_PIN", "2468")
        if secrets.compare_digest(request.form.get("pin", ""), expected):
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Incorrect PIN.")
    return render_template("login.html")


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        image = request.files.get("image")
        try:
            name, short, description, price = validated_fields()
            if not image or not image.filename:
                raise ValueError("Please choose a photo.")
            image_path = save_image(image)
            with get_db() as db:
                db.execute(
                    "INSERT INTO cocktails "
                    "(name, short_description, description, image, price) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (name, short, description, image_path, price),
                )
            flash(f"{name} was added.", "success")
            return redirect(url_for("admin"))
        except ValueError as exc:
            flash(str(exc))

    with get_db() as db:
        cocktails = db.execute(
            "SELECT * FROM cocktails ORDER BY created_at DESC, id DESC"
        ).fetchall()
    return render_template("admin.html", cocktails=cocktails)


@app.route("/admin/edit/<int:cocktail_id>", methods=["GET", "POST"])
def edit_cocktail(cocktail_id):
    admin_required()
    with get_db() as db:
        cocktail = db.execute(
            "SELECT * FROM cocktails WHERE id = ?", (cocktail_id,)
        ).fetchone()
    if cocktail is None:
        abort(404)

    if request.method == "POST":
        try:
            name, short, description, price = validated_fields()
            image_path = cocktail["image"]
            replacement = request.files.get("image")
            if replacement and replacement.filename:
                image_path = save_image(replacement)
            with get_db() as db:
                db.execute(
                    "UPDATE cocktails SET name = ?, short_description = ?, "
                    "description = ?, image = ?, price = ?, "
                    "image_position = 'center' WHERE id = ?",
                    (name, short, description, image_path, price, cocktail_id),
                )
            if image_path != cocktail["image"] and cocktail["image"].startswith("uploads/"):
                (BASE_DIR / "static" / cocktail["image"]).unlink(missing_ok=True)
            flash(f"{name} was updated.", "success")
            return redirect(url_for("admin"))
        except ValueError as exc:
            flash(str(exc))
    return render_template("edit.html", cocktail=cocktail)


@app.post("/admin/delete/<int:cocktail_id>")
def delete_cocktail(cocktail_id):
    admin_required()
    with get_db() as db:
        cocktail = db.execute(
            "SELECT * FROM cocktails WHERE id = ?", (cocktail_id,)
        ).fetchone()
        if cocktail is None:
            abort(404)
        db.execute("DELETE FROM cocktails WHERE id = ?", (cocktail_id,))
    if cocktail["image"].startswith("uploads/"):
        (BASE_DIR / "static" / cocktail["image"]).unlink(missing_ok=True)
    flash(f"{cocktail['name']} was deleted.", "success")
    return redirect(url_for("admin"))


@app.post("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.errorhandler(413)
def upload_too_large(_error):
    flash("The image is too large. Maximum size is 12 MB.")
    return redirect(url_for("admin"))


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
