"""
Generate a crisp, bold app icon for CS2 CFG Vault.
Uses a shield + crosshair motif that reads clearly at all sizes.
"""

import os
import struct
import io
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]
PNG_SIZE = 512


def create_icon(output_dir: str):
    """Generate icon at 1024px for maximum quality, then downsample."""
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    M = 80           # margin
    R = 220          # corner radius
    box = [M, M, S - M, S - M]

    # ── Background: dark rounded rect with subtle gradient feel ──
    # Base fill
    draw.rounded_rectangle(box, radius=R, fill=(28, 28, 34, 255))

    # Subtle top-left highlight
    overlay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for y in range(S // 2):
        t = 1 - y / (S // 2)
        a = int(50 * t * t)
        if a > 0:
            odraw.line([(M, y + M), (S - M, y + M)], fill=(108, 92, 231, a), width=1)
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    # ── Outer border ──
    draw.rounded_rectangle(box, radius=R, outline=(255, 255, 255, 30), width=4)

    # ── Shield shape ──
    cx, cy = S // 2, S // 2 - 10
    sw, sh = 340, 380
    sx0, sy0 = cx - sw // 2, cy - sh // 2

    # Shield shadow
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [sx0 + 10, sy0 + 10, sx0 + sw + 10, sy0 + sh + 10],
        radius=36, fill=(0, 0, 0, 100),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    img = Image.alpha_composite(img, shadow)
    draw = ImageDraw.Draw(img)

    # Shield body
    draw.rounded_rectangle(
        [sx0, sy0, sx0 + sw, sy0 + sh], radius=36,
        fill=(20, 20, 26, 220), outline=(108, 92, 231, 200), width=6,
    )

    # ── Crosshair / Target symbol inside shield ──
    # Outer ring
    r_outer = 90
    r_inner = 32
    cx_shield = cx
    cy_shield = cy + 10

    # Ring
    draw.ellipse(
        [cx_shield - r_outer, cy_shield - r_outer,
         cx_shield + r_outer, cy_shield + r_outer],
        outline=(108, 92, 231, 230), width=12,
    )
    # Inner dot
    draw.ellipse(
        [cx_shield - r_inner, cy_shield - r_inner,
         cx_shield + r_inner, cy_shield + r_inner],
        fill=(108, 92, 231, 220),
    )
    # Crosshair lines (vertical + horizontal)
    line_width = 10
    # Vertical (top)
    draw.rectangle(
        [cx_shield - line_width // 2, sy0 + 40,
         cx_shield + line_width // 2, cy_shield - r_outer],
        fill=(108, 92, 231, 220),
    )
    # Vertical (bottom)
    draw.rectangle(
        [cx_shield - line_width // 2, cy_shield + r_outer,
         cx_shield + line_width // 2, sy0 + sh - 40],
        fill=(108, 92, 231, 220),
    )
    # Horizontal (left)
    draw.rectangle(
        [sx0 + 40, cy_shield - line_width // 2,
         cx_shield - r_outer, cy_shield + line_width // 2],
        fill=(108, 92, 231, 220),
    )
    # Horizontal (right)
    draw.rectangle(
        [cx_shield + r_outer, cy_shield - line_width // 2,
         sx0 + sw - 40, cy_shield + line_width // 2],
        fill=(108, 92, 231, 220),
    )

    # ── "CFG" text at bottom of shield ──
    # We draw a simple bar-code style "C F G" since we can't rely on fonts
    bar_color = (255, 255, 255, 200)
    bar_margin = 28
    text_y = sy0 + sh - 42
    segments = [
        (sx0 + 60, sx0 + 100),   # C
        (sx0 + 108, sx0 + 118),  # -
        (sx0 + 126, sx0 + 166),  # F
        (sx0 + 174, sx0 + 184),  # -
        (sx0 + 192, sx0 + 232),  # G
    ]
    for seg_idx, (x1, x2) in enumerate(segments):
        if seg_idx % 2 == 0:
            # Letter block
            h = 20
            y1 = text_y
            draw.rounded_rectangle(
                [x1, y1, x2, y1 + h], radius=4, fill=bar_color,
            )
            # Small vertical accent
            draw.rounded_rectangle(
                [x1 + 6, y1 - 14, x1 + 14, y1 - 2], radius=3,
                fill=(108, 92, 231, 180),
            )
        else:
            # Dot separator
            dot_y = text_y + 6
            draw.ellipse(
                [x1, dot_y, x2, dot_y + 10], fill=(108, 92, 231, 160),
            )

    # ── Save ──
    # PNG at 512
    png = img.resize((PNG_SIZE, PNG_SIZE), Image.LANCZOS)
    png_path = os.path.join(output_dir, "icon.png")
    png.save(png_path, "PNG")

    # ICO
    ico_path = os.path.join(output_dir, "app_icon.ico")
    _save_ico(ico_path, img)

    # Also save a 256px PNG
    png256 = img.resize((256, 256), Image.LANCZOS)
    png256.save(os.path.join(output_dir, "icon256.png"), "PNG")

    kb = os.path.getsize(png_path) / 1024
    print(f"icon.png: {kb:.0f} KB (512x512)")
    print(f"app_icon.ico: multi-size (16-256px)")
    print("Done!")


def _save_ico(path, img_1024):
    """Build a proper ICO file with embedded PNGs at each size."""
    sizes = [16, 24, 32, 48, 64, 128, 256]
    png_data = {}
    for s in sizes:
        resized = img_1024.resize((s, s), Image.LANCZOS)
        buf = io.BytesIO()
        resized.save(buf, "PNG")
        png_data[s] = buf.getvalue()

    header = struct.pack("<HHH", 0, 1, len(sizes))
    offset = 6 + 16 * len(sizes)
    entries = b""
    for s in sizes:
        data = png_data[s]
        w = s if s < 256 else 0
        h = s if s < 256 else 0
        entries += struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(data), offset)
        offset += len(data)

    with open(path, "wb") as f:
        f.write(header)
        f.write(entries)
        for s in sizes:
            f.write(png_data[s])


if __name__ == "__main__":
    create_icon(os.path.dirname(os.path.abspath(__file__)))
