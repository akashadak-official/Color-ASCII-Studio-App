from PIL import Image, ImageDraw, ImageEnhance, ImageFont

DEFAULT_CHARS = " .:-+*#%@"


def load_font(size: int = 14):
    for font_name in ["consolab.ttf", "DejaVuSansMono-Bold.ttf", "Courier New Bold.ttf"]:
        try:
            return ImageFont.truetype(font_name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def generate_color_ascii(image_path: str, width: int = 135, brightness: float = 1.8, chars: str = DEFAULT_CHARS):
    cut = Image.open(image_path).convert("RGBA")
    img = Image.new("RGB", cut.size, "black")
    img.paste(cut, mask=cut)

    w = max(20, min(width, 300))
    h = max(1, int(img.height / img.width * w * 8 / 14))
    img = img.resize((w, h))
    img = ImageEnhance.Brightness(img).enhance(brightness)
    gray = img.convert("L")

    font = load_font(14)
    out = Image.new("RGB", (w * 8, h * 14), "black")
    draw = ImageDraw.Draw(out)

    max_idx = len(chars) - 1
    ascii_lines = []

    for y in range(h):
        row_chars = []
        for x in range(w):
            b = gray.getpixel((x, y))
            rgb = img.getpixel((x, y))
            c = chars[b * max_idx // 255]
            row_chars.append(c)
            draw.text((x * 8, y * 14), c, fill=rgb, font=font)
        ascii_lines.append("".join(row_chars))

    return out, "\n".join(ascii_lines), w * h