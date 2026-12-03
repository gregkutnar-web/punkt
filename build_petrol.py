#!/usr/bin/env python3
"""Meni karta PETROL ponudba, A4 pokonci (210 × 297 mm), 1 stran, 3×3 mreža brez cen.

Uporaba: python3 build_petrol.py <petrolSvg.svg> [izhod.svg]
Podoba: Petrolov CGP (bela, rdeča #E30613, temno siva), brez Odiseja elementov.
"""
import base64
import io
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

import build_letaki as bl
from build_letaki import text

MM = 72 / 25.4
W, H = round(210 * MM, 2), round(297 * MM, 2)  # 595.28 x 841.89 pt
M = 40.0
RED, INK, WHITE, GREY = "#E30613", "#1d1d1b", "#ffffff", "#f1f1f1"

ITEMS = ["Vino belo", "Vino rdeče", "Točeno pivo 0,3 l", "Gin Tonic", "Juice vodka", "Whiskey cola",
         "Voda gazirana / negazirana", "Fruc pomaranča / limona", "Studena ledeni čaj"]
FOOT = ["Alergeni so navedeni v tabeli pri šanku.", bl.FOOT[1]]


def load_logo(path):
    root = ET.parse(path).getroot()
    vb = [float(v) for v in root.get("viewBox").split()]
    out = []
    for el in root.iter():
        if el.tag.endswith("}path"):
            out.append(f'<path d="{el.get("d")}" fill="{el.get("fill")}" fill-rule="evenodd"/>')
    return "".join(out), vb[2], vb[3]


IMG = Path("/tmp/claude-0/-home-user-punkt/8c21b477-d27f-59f1-8152-c812ac447923/images")
PHOTOS = {"Vino belo": "8.png", "Vino rdeče": "7.png", "Točeno pivo 0,3 l": "3.webp", "Gin Tonic": "gin.png",
          "Juice vodka": "6.png", "Whiskey cola": "5.webp", "Voda gazirana / negazirana": "4.png",
          "Fruc pomaranča / limona": "2.png", "Studena ledeni čaj": "1.png"}


def photo(name):
    f = IMG / PHOTOS.get(name, "")
    if not f.is_file():
        return None
    im = Image.open(f).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox())
    im.thumbnail((600, 600))
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return base64.b64encode(b.getvalue()).decode(), im.size


def frame(x, y, w, h, name):
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower().replace("č", "c").replace("š", "s")).strip("_")
    box = (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{GREY}" '
           f'stroke="{RED}" stroke-width="0.8"/>')
    ph = photo(name)
    if not ph:
        return f'<g id="placeholder_slika_{slug}">{box}' + text(x + w / 2, y + h / 2 + 3, "slika izdelka", 8.5, 500, INK, anchor="middle", op=0.4) + "</g>"
    b64, (iw, ih) = ph
    pad = 9.0
    k = min((w - 2 * pad) / iw, (h - 2 * pad) / ih)
    dw, dh = iw * k, ih * k
    uri = "data:image/png;base64," + b64
    return (f'<g id="slika_{slug}">{box}<image x="{x + (w - dw) / 2:.2f}" y="{y + (h - dh) / 2:.2f}" width="{dw:.2f}" '
            f'height="{dh:.2f}" href="{uri}" xlink:href="{uri}"/></g>')


def build(logo):
    svg, lw, lh = logo
    s = 130 / lw
    p = [f'<rect id="ozadje" width="{W}" height="{H}" fill="{WHITE}"/>',
         f'<g id="logotip_petrol" transform="translate({M} 40) scale({s:.5f})">{svg}</g>',
         text(W - M, 40 + lh * s - 2, "petek, 4. 12. 2026", 14, 600, INK, anchor="end", gid="datum"),
         f'<rect id="crta_glava" x="{M}" y="{40 + lh * s + 16:.2f}" width="{W - 2 * M}" height="2" fill="{RED}"/>',
         text(M, 142, "ponudba", 40, 700, INK, gid="naslov_ponudba")]
    gap = 14.0
    fw, fh, y0, pitch = (W - 2 * M - 2 * gap) / 3, 150.0, 170.0, 200.0
    pics, txt = [], []
    for i, name in enumerate(ITEMS):
        r, c = divmod(i, 3)
        x, y = M + c * (fw + gap), y0 + r * pitch
        pics.append(frame(x, y, fw, fh, name))
        txt.append(text(x, y + fh + 18, name, 10.5, 600, INK))
    p.append('<g id="slike">' + "".join(pics) + "</g>")
    p.append('<g id="ponudba">' + "".join(txt) + "</g>")
    p.append(f'<g id="podnozje"><rect x="{M}" y="{H - 64}" width="{W - 2 * M}" height="0.6" fill="{INK}" fill-opacity="0.35"/>'
             + text(M, H - 48, FOOT[0], 7, 400, INK, op=0.75, gid="podnozje_1")
             + text(M, H - 38, FOOT[1], 7, 400, INK, op=0.75, gid="podnozje_2") + "</g>")
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="{bl.NS}" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
            f'<title>PETROL ponudba, A4 (210 × 297 mm)</title>\n<g id="stran_petrol_A4">{"".join(p)}</g>\n</svg>')


def main():
    bl.AI_FONTS = True
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "letaki/petrol_a4.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(load_logo(sys.argv[1])), encoding="utf8")
    print(out, f"{out.stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
