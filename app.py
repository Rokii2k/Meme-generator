
import os
import uuid
from pathlib import Path

from flask import Flask, render_template, request, url_for
from PIL import Image, ImageDraw, ImageFont, ImageSequence
from werkzeug.utils import secure_filename

# Inicializacija Flask aplikacije
app = Flask(__name__)

# Osnovne nastavitve
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"
FONT_FOLDER = BASE_DIR / "fonts"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}


# Preverjanje dovoljene končnice datoteke
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# Nalaganje pisave za meme
def get_font(size):
    font_path = FONT_FOLDER / "Anton-Regular.ttf"

    try:
        return ImageFont.truetype(str(font_path), size)
    except OSError:
        return ImageFont.load_default()


# Prilagoditev velikosti besedila glede na širino slike

def fit_font(draw, text, image_width, image_height):
    max_width = int(image_width * 0.90)
    max_height = int(image_height * 0.20)

    size = max(18, int(image_width * 0.11))

    while size >= 12:
        font = get_font(size)
        lines = []
        current_line = ""

        for word in text.split():
            test_line = f"{current_line} {word}".strip()

            if draw.textlength(test_line, font=font) <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)

        wrapped_text = "\n".join(lines)
        stroke = max(2, size // 15)
        spacing = int(size * 0.12)

        bbox = draw.multiline_textbbox(
            (0, 0),
            wrapped_text,
            font=font,
            stroke_width=stroke,
            spacing=spacing,
            align="center"
        )

        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        if text_width <= max_width and text_height <= max_height:
            return font, wrapped_text

        size -= 2

    return get_font(12), text



def add_meme_text(image, top_text, bottom_text):
    image = image.convert("RGB")
    draw = ImageDraw.Draw(image)

    width, height = image.size

    def draw_centered_text(text, is_bottom=False):
        if not text:
            return

        font, wrapped_text = fit_font(
            draw, text, width, height
        )

        stroke = max(2, getattr(font, "size", 24) // 15)
        spacing = int(getattr(font, "size", 24) * 0.12)

        bbox = draw.multiline_textbbox(
            (0, 0),
            wrapped_text,
            font=font,
            stroke_width=stroke,
            spacing=spacing,
            align="center"
        )

        text_width = bbox[2] - bbox[0]

        # Natančno centriranje po širini.
        x = (width - text_width) / 2 - bbox[0]

        if is_bottom:
            y = height * 0.96 - bbox[3]
        else:
            y = height * 0.04 - bbox[1]

        draw.multiline_text(
            (x, y),
            wrapped_text,
            font=font,
            fill="white",
            stroke_width=stroke,
            stroke_fill="black",
            spacing=spacing,
            align="center"
        )

    draw_centered_text(top_text)
    draw_centered_text(bottom_text, is_bottom=True)

    return image




# Pretvorba posamezne sličice GIF-a
def process_gif(input_path, output_path, top_text, bottom_text):
    with Image.open(input_path) as gif:
        frames = []
        durations = []

        for frame in ImageSequence.Iterator(gif):
            processed = add_meme_text(
                frame.copy(), top_text, bottom_text
            )

            # GIF uporablja barvno paleto
            processed = processed.quantize(
                colors=256,
                method=Image.Quantize.MEDIANCUT
            )

            frames.append(processed)
            durations.append(frame.info.get("duration", 100))

        if not frames:
            raise ValueError("GIF ne vsebuje nobene sličice.")

        loop = gif.info.get("loop", 0)

        frames[0].save(
            output_path,
            format="GIF",
            save_all=True,
            append_images=frames[1:],
            duration=durations,
            loop=loop,
            disposal=2,
            optimize=False,
        )


# Glavna stran aplikacije
@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":

        file = request.files.get("image")
        top_text = request.form.get("top_text", "").strip()
        bottom_text = request.form.get("bottom_text", "").strip()

        # Preverjanje naložene datoteke
        if not file or file.filename == "":
            return render_template(
                "index.html", error="Prosim, izberi sliko ali GIF."
            )

        if not allowed_file(file.filename):
            return render_template(
                "index.html",
                error="Dovoljene so samo PNG, JPG in GIF datoteke."
            )

        original_name = secure_filename(file.filename)
        extension = original_name.rsplit(".", 1)[1].lower()

        # Ustvarjanje unikatnih imen datotek
        unique_id = uuid.uuid4().hex
        input_path = UPLOAD_FOLDER / f"{unique_id}_original.{extension}"

        output_extension = "gif" if extension == "gif" else "png"
        output_name = f"{unique_id}_meme.{output_extension}"
        output_path = UPLOAD_FOLDER / output_name

        try:
            file.save(str(input_path))

            # Preverjanje, ali je datoteka veljavna slika
            with Image.open(input_path) as image:
                image.verify()

            # Obdelava GIF-a ali običajne slike
            if extension == "gif":
                process_gif(
                    input_path,
                    output_path,
                    top_text,
                    bottom_text
                )
            else:
                with Image.open(input_path) as image:
                    meme = add_meme_text(
                        image.copy(),
                        top_text,
                        bottom_text
                    )
                    meme.save(output_path, format="PNG")

            return render_template(
                "index.html",
                generated_image=url_for(
                    "static",
                    filename=f"uploads/{output_name}"
                )
            )

        except (OSError, ValueError) as e:
            import traceback
            print("Napaka pri obdelavi: ", repr(e))
            traceback.print_exc()
            return render_template(
                "index.html",
                error="Datoteke ni bilo mogoče obdelati. Poskusi z drugo sliko."
            )

        finally:
            if input_path.exists():
                input_path.unlink()

    return render_template("index.html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
