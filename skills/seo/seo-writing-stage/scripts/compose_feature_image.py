"""Crop a raw AI image to 16:9, keep clear space under the logo, paste the real logo.

Usage: python compose_feature_image.py RAW.png LOGO.png OUT.jpg [--width 1600 --height 900]
       [--logo-x 64 --logo-y 64 --logo-width 330 --gap 48]
Layout expected: white text panel on the left, photo on the right, logo corner left empty.
The defaults are only a starting point: measure the site's live images first.
Needs: pip install pillow
"""
import argparse
from PIL import Image


def compose(raw, logo, out, W=1600, H=900, lx=64, ly=64, lw=330, gap=48):
    im = Image.open(raw).convert("RGB")
    w, h = im.size
    tw = round(h * W / H)
    if tw <= w:
        im = im.crop(((w - tw) // 2, 0, (w - tw) // 2 + tw, h))
    else:
        th = round(w * H / W)
        im = im.crop((0, (h - th) // 2, w, (h - th) // 2 + th))
    im = im.resize((W, H), Image.LANCZOS)
    lo = Image.open(logo).convert("RGBA")
    lo = lo.resize((lw, round(lo.size[1] * lw / lo.size[0])), Image.LANCZOS)
    bottom = ly + lo.size[1]
    px = im.convert("L").load()
    rows = range(int(H * .24), int(H * .79), 5)
    # photo edge: first column that is mostly non-white
    edge = next((x for x in range(int(W * .27), int(W * .67))
                if sum(px[x, y] < 235 for y in rows) > len(rows) * .89), None)
    if edge is None:
        raise SystemExit("no photo found on the right: the image needs a white text panel on the left and a photo on the right")
    edge -= 6
    ink = [y for y in range(20, H - 10) if any(px[x, y] < 190 for x in range(60, edge - 4, 2))]
    if not ink:
        raise SystemExit("no title text found on the left panel")
    top, last = ink[0], ink[-1]
    note = "title not moved"
    if top < bottom + gap:
        y0, y1, new = top - 6, last + 8, bottom + gap - 6
        scale = min(1, (int(H * .93) - new) / (y1 - y0))
        left = next(x for x in range(40, edge) if any(px[x, y] < 190 for y in range(top, last, 3)))
        block = im.crop((0, y0, edge, y1)).resize(
            (round(edge * scale), round((y1 - y0) * scale)), Image.LANCZOS)
        im.paste(im.getpixel((30, H // 2)), (0, y0, edge, y1))
        im.paste(block.crop((round(left * scale) - 8, 0, *block.size)), (left - 8, new))
        note = f"title moved {top}->{new + 6}, scale {scale:.2f}"
    im.paste(lo, (lx, ly), lo)
    im.save(out, "JPEG", quality=90, optimize=True, progressive=True)
    print(out, im.size, note)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("raw"); p.add_argument("logo"); p.add_argument("out")
    for name, default in (("width", 1600), ("height", 900), ("logo-x", 64),
                          ("logo-y", 64), ("logo-width", 330), ("gap", 48)):
        p.add_argument("--" + name, type=int, default=default)
    a = p.parse_args()
    compose(a.raw, a.logo, a.out, a.width, a.height, a.logo_x, a.logo_y, a.logo_width, a.gap)
