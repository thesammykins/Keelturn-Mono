"""Alternates and optional operators that leave one cursor stop per cell."""

import json

from draw import W, patch
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen

OPERATORS = ("<->", "===", "-->", "<--", "==>", "->", "<-", "=>", "==")


def operator(code, h):
    pen = TTGlyphPen(None)
    width = W * len(code)

    def path(points):
        # Draw about the centre of the math operators.
        pen.moveTo((points[0][0], points[0][1] + 302))
        for x, y in points[1:]:
            pen.lineTo((x, y + 302))
        pen.closePath()

    if code in ("==", "==="):
        for y in [-175, 0, 175] if len(code) == 3 else [-94, 94]:
            path([(92, y + h), (width - 92, y + h), (width - 92, y - h), (92, y - h)])
    else:
        offset = 94 if "=" in code else 0
        start = width - 110 - 3 * h - offset
        # A shaft ends at the inside of each head. Never put an edge at
        # the column boundary: two antialiased fills leave a pale strip.
        head = [
            (start, h + offset),
            (width - 408 - h, 251 - h),
            (width - 408 + h, 251 + h),
            (width - 85 + h, round(0.55 * h)),
        ]
        head += [(x, -y) for x, y in reversed(head)]
        pts = head if code.endswith(">") else [(width - 92, h), (width - 92, -h)]
        if code.startswith("<"):
            pts += [(width - x, -y) for x, y in head]
        else:
            pts += [(92, -h - offset)]
            if offset:
                pts += [
                    (92, h - offset),
                    (start + 2 * h, h - offset),
                    (start + offset + h, 0),
                    (start + 2 * h, offset - h),
                    (92, offset - h),
                ]
            pts += [(92, h + offset)]
        path(pts)
    return pen.glyph()


def features(font, text, folder):
    styles = json.loads((folder / "styles.json").read_bytes())
    symbols, separators = patch(font, styles)
    cmap = font.getBestCmap()
    rules = [
        "languagesystem DFLT dflt; languagesystem latn dflt; languagesystem grek dflt;"
    ]
    for style in styles:
        tag = style["tag"]
        rules.append(f'feature {tag} {{ featureNames {{ name "{style["name"]}"; }};')
        for a, b in style["replace"].items():
            rules.append(f"sub {a} by {b};")
        rules.append(f"}} {tag};")
    zero = next(iter(styles[0]["replace"].items()))
    rules.append("feature zero {{ sub {} by {}; }} zero;".format(*zero))
    spans = {}
    patterns = []
    font["glyf"]["continuation"] = TTGlyphPen(None).glyph()
    font["hmtx"]["continuation"] = (W, 0)
    rules.append("lookup rest {")
    for ch in sorted(set("".join(OPERATORS))):
        rules.append(f"sub {cmap[ord(ch)]} by continuation;")
    rules.append("} rest;")
    for i, code in enumerate(OPERATORS):
        out = f"op{i}"
        spans[out] = code
        text[out] = {w: operator(code, h) for w, h in [(100, 20), (400, 38), (900, 59)]}
        g = text[out][400]
        g.recalcBounds(font["glyf"])
        font["glyf"][out] = g
        font["hmtx"][out] = (W, g.xMin)
        rules.append(
            f"lookup start{i} {{ sub {cmap[ord(code[0])]} by {out}; }} start{i};"
        )
        marked = [
            f"{cmap[ord(ch)]}' lookup {('rest' if j else f'start{i}')}"
            for j, ch in enumerate(code)
        ]
        patterns.append("sub " + " ".join(marked) + ";")
    font.setGlyphOrder(font["glyf"].glyphOrder)
    rules += ["feature dlig {", *patterns, "} dlig;"]
    addOpenTypeFeaturesFromString(font, "\n".join(rules))
    return {
        "symbols": symbols,
        "separators": separators,
        "operators": spans,
        "dotted_rings": {cmap[ord("0")]},
    }
