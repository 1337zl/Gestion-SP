"""Image du terrain avec les joueurs placés (Pillow). Si Pillow est absent, l'image est simplement omise."""
from __future__ import annotations

import io

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_OK = True
except Exception:  # pragma: no cover
    PIL_OK = False

W, H = 720, 900


def _font(size: int):
    for path in ("DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc",
                 "arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


def render_pitch(slots: list[dict], names: dict[str, str], formation: str) -> bytes | None:
    """slots : titulaires actifs (avec row/col/ncols/nrows/code) ; names : clé -> pseudo (absent = poste vide)."""
    if not PIL_OK or not slots:
        return None
    img = Image.new("RGB", (W, H), (34, 120, 48))
    d = ImageDraw.Draw(img)
    for i in range(0, H, 90):
        if (i // 90) % 2 == 0:
            d.rectangle([0, i, W, i + 90], fill=(38, 128, 52))
    line = (235, 245, 235)
    m = 30
    d.rectangle([m, m, W - m, H - m], outline=line, width=4)
    d.line([m, H // 2, W - m, H // 2], fill=line, width=4)
    d.ellipse([W // 2 - 80, H // 2 - 80, W // 2 + 80, H // 2 + 80], outline=line, width=4)
    for top in (True, False):
        y0, y1 = (m, m + 150) if top else (H - m - 150, H - m)
        d.rectangle([W // 2 - 170, y0, W // 2 + 170, y1], outline=line, width=4)
        yb = (m, m + 60) if top else (H - m - 60, H - m)
        d.rectangle([W // 2 - 80, yb[0], W // 2 + 80, yb[1]], outline=line, width=4)
    f_title, f_code, f_name = _font(30), _font(20), _font(19)
    d.text((W // 2, 12), f"Formation {formation}", font=f_title, fill=(255, 255, 255), anchor="mt")
    nrows = slots[0]["nrows"]
    for s in slots:
        y = int(H - 110 - (H - 260) * (s["row"] / max(1, nrows - 1))) if nrows > 1 else H - 110
        x = int(W * (s["col"] + 1) / (s["ncols"] + 1))
        name = names.get(s["key"])
        color = (30, 90, 200) if name else (90, 90, 90)
        d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=color, outline=(255, 255, 255), width=3)
        d.text((x, y), s["code"], font=f_code, fill=(255, 255, 255), anchor="mm")
        label = (name or "libre")[:13]
        d.text((x, y + 44), label, font=f_name, fill=(255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(10, 40, 15))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()
