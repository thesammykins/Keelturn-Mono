"""Print the GitHub plates from a checked build. No system fonts or fallbacks."""

import argparse
import json
import math
import unicodedata
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, features
from settings import OPERATORS

navy = "#0B2229"
paper = "#F6F4E9"
citron = "#E3FB64"
sea = "#5ADBC4"
faint = "#A2C2C3"
teal = "#18635E"
W = 1792


@lru_cache(maxsize=48)
def face(size, weight, width, slant):
    f = ImageFont.truetype(source, size, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_axes([weight, width, slant])
    return f


def put(
    im,
    x,
    baseline,
    text,
    size,
    colour,
    weight=450,
    width=100,
    slant=0,
    anchor="ls",
    tag=None,
):
    missing = set(map(ord, text)) - coverage
    if missing:
        raise ValueError(f"Unmapped in specimen: {missing}")
    d = ImageDraw.Draw(im)
    style = {
        "font": face(size, weight, width, slant),
        "anchor": anchor,
        "direction": "ltr",
        "features": [tag] if tag else [],
    }
    l, t, r, b = d.textbbox((x, baseline), text, **style)
    if not (0 <= l <= r <= im.width and 0 <= t <= b <= im.height):
        raise ValueError((text, l, t, r, b, im.size))
    d.text((x, baseline), text, fill=colour, **style)


def cover():
    # A fan of nested, wind-filled sails. Supersample the linework only.
    scale = 3
    im = Image.new("RGB", (W * scale, 810 * scale), navy)
    d = ImageDraw.Draw(im)

    def line(points, colour, stroke=2):
        d.line(
            [(round(x * scale), round(y * scale)) for x, y in points],
            fill=colour,
            width=stroke * scale,
            joint="curve",
        )

    for i in range(31):
        t = i / 30
        us = [j / 160 for j in range(161)]
        line(
            [
                (
                    1510 - 206 * u + t * (372 * u + 515 * u * (1 - u)),
                    74 + (491 - 57 * t) * u,
                )
                for u in us
            ],
            citron if i % 6 == 0 else sea,
            4,
        )
        if i % 2 == 0:
            line(
                [
                    (
                        1444 - 190 * u - t * (187 * u + 337 * u * (1 - u)),
                        167 + (401 - 14 * t) * u,
                    )
                    for u in us
                ],
                citron,
                5,
            )
    for j in range(14):
        t = j / 13
        start, end = 995 + 314 * t, 1688 - 172 * t
        line(
            [
                (
                    start + (end - start) * i / 110,
                    626 + 100 * t - 43 * (i / 110) ** 2 + 11 * math.sin(i / 17 - 2 * t),
                )
                for i in range(111)
            ],
            sea if j > 2 else citron,
            3,
        )
    im = im.resize((W, 810), Image.Resampling.LANCZOS)
    put(im, 86, 108, "VARIABLE MONOSPACE", 31, sea, 550)
    put(im, 72, 354, "Keelturn", 208, paper, 610, 96)
    put(im, 72, 552, "Mono", 208, citron, 610, 96)
    put(im, 86, 714, "100–900   /   60–100%   /   0° to −16°", 34, paper, 400)
    im.save(out / "keelturn.png")


def ranges():
    im = Image.new("RGB", (W, 846), paper)
    for i, (label, x) in enumerate([("WEIGHT", 76), ("WIDTH", 645), ("SLANT", 1214)]):
        put(im, x, 89, label, 31, teal, 650)
        for j in range(5):
            w, d, s = (
                (100 + 200 * j, 100, 0)
                if i == 0
                else (450, 100 - 10 * j, 0)
                if i == 1
                else (450, 100, -4 * j)
            )
            y = 224 + 135 * j
            put(im, x, y - 20, [str(w), str(d) + "%", str(s) + "°"][i], 34, teal)
            put(im, x + 126, y, "Ag0{}", 110, navy, w, d, s)
    im.save(out / "axes.png")


def alternates(styles):
    im = Image.new("RGB", (W, 240 + 100 * len(styles)), navy)
    for x, caption in [
        (70, "SET"),
        (241, "FORM"),
        (885, "DEFAULT"),
        (1318, "ALTERNATE"),
    ]:
        put(im, x, 89, caption, 30, sea, 550)
    for i, style in enumerate(styles):
        y = 202 + i * 100
        put(im, 70, y, style["tag"], 41, citron)
        put(im, 241, y, style["name"], 38, paper, 400)
        row = "".join(style["map"])
        for x, tag in [(885, None), (1318, style["tag"])]:
            put(im, x, y, row, 65, faint if not tag else paper, 500, tag=tag)
    im.save(out / "sets.png")
    im = Image.new("RGB", (W, 375), navy)
    for i in range(2):
        y = 139 + i * 144
        put(im, 70, y, ["Default", "dlig"][i], 42, sea)
        for n, op in enumerate(OPERATORS):
            put(
                im,
                370 + n * 161,
                y,
                op,
                82,
                paper if not i else citron,
                500,
                anchor="ms",
                tag="dlig" if i else None,
            )
    im.save(out / "operators.png")


def atlas():
    vendor = (
        Path(__file__).resolve().parents[1]
        / "sources/vendor/SymbolsNerdFontMono-Regular.ttf"
    )
    icons = TTFont(vendor).getBestCmap()
    grid = set(range(0x2500, 0x25A0)) | set(range(0x2800, 0x2900))
    text = coverage - grid - icons.keys()
    sheets = [
        ("Text and notation", "text", sorted(text)),
        ("Box drawing, blocks and Braille", "grid", sorted(grid)),
    ]
    symbols = sorted(icons)
    for i in range(0, len(symbols), 512):
        n = i // 512 + 1
        sheets.append(
            (f"Nerd Fonts   /   {n:02d}", f"symbols-{n:02d}", symbols[i : i + 512])
        )
    seen = set()
    index = [
        "# Character sheets",
        "",
        "Select a sheet for the full-size PNG. Each label gives the hexadecimal Unicode value. The [index](index.tsv) pairs every value with its Unicode or Nerd Fonts name.",
        "",
        "| Sheet | First | Last | Characters |",
        "| --- | --- | --- | ---: |",
    ]
    entries = ["Code point\tName\tSheet"]
    for title, slug, points in sheets:
        if seen.intersection(points):
            raise ValueError("A character appears twice")
        seen.update(points)
        step = 121
        im = Image.new("RGB", (W, 212 + step * math.ceil(len(points) / 16)), paper)
        put(im, 64, 86, title, 49, navy, 650)
        put(
            im,
            W - 64,
            84,
            f"U+{points[0]:04X} .. U+{points[-1]:04X}",
            35,
            teal,
            anchor="rs",
        )
        for pos, c in enumerate(points):
            row, col = divmod(pos, 16)
            x = 116 + 104 * col
            y = 213 + step * row
            glyph = chr(c)
            if c in (32, 160, 0x2800, 0xEC03):
                put(
                    im,
                    x,
                    y - 12,
                    ["SP", "NBSP", "BLANK", "EMPTY"][
                        (32, 160, 0x2800, 0xEC03).index(c)
                    ],
                    25,
                    teal,
                    anchor="ms",
                )
            else:
                put(im, x, y, glyph, 69 if c in icons else 63, navy, 400, anchor="ms")
            put(im, x, y + 46, f"{c:04X}", 25, teal, 500, anchor="ms")
            entries.append(
                f"U+{c:04X}\t{icons.get(c) or unicodedata.name(glyph)}\t{slug}.png"
            )
        im.save(out / (slug + ".png"))
        index.append(
            f"| [{title}]({slug}.png) | U+{points[0]:04X} | U+{points[-1]:04X} | {len(points)} |"
        )
    if seen != coverage or len(entries) != len(coverage) + 1:
        raise ValueError("Incomplete character sheet")
    (out / "README.md").write_text("\n".join(index) + "\n")
    (out / "index.tsv").write_text("\n".join(entries) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--samples-only", action="store_true")
    args = parser.parse_args()
    if not features.check("raqm"):
        raise SystemExit("Pillow needs libraqm to shape alternate forms.")
    source = args.build / "fonts/KeelturnMono-VF.ttf"
    coverage = set(TTFont(source).getBestCmap())
    out = args.build / "specimen"
    out.mkdir(exist_ok=True)
    cover()
    ranges()
    alternates(json.loads((args.build / "styles.json").read_bytes()))
    if not args.samples_only:
        atlas()
