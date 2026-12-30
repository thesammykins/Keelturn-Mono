"""Draw the terminal grid and fit the pinned Nerd Fonts symbol face."""

import hashlib
import unicodedata
from itertools import chain
from pathlib import Path

from fontTools.fontBuilder import FontBuilder, buildCmapSubTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

root = Path(__file__).resolve().parents[1] / "sources"
U = 1010
D = -280
W = 600
H = U - D
X = W // 2
Y = (U + D) // 2


def cell(c, weight):
    p = TTGlyphPen(None)

    def shape(points):
        # Clockwise, so adjacent pen segments union under nonzero fill.
        if (
            sum(
                a[0] * b[1] - a[1] * b[0]
                for a, b in zip(points, points[1:] + points[:1])
            )
            > 0
        ):
            points.reverse()
        p.moveTo(points[0])
        for pt in points[1:]:
            p.lineTo(pt)
        p.closePath()

    def box(l, b, r, t):
        l, r = sorted((round(l), round(r)))
        b, t = sorted((round(b), round(t)))
        if l < r and b < t:
            shape([(l, b), (l, t), (r, t), (r, b)])

    half = 36 + (weight - 400) // 20
    if 0x2800 <= c <= 0x28FF:
        for bit, (col, row) in enumerate(
            [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]
        ):
            if c & (1 << bit):
                x, y = 157 + 286 * col, 800 - 290 * row
                r = half + 39
                p.moveTo((x - r, y))
                p.qCurveTo(
                    (x - r, y + r),
                    (x + r, y + r),
                    (x + r, y - r),
                    (x - r, y - r),
                    (x - r, y),
                )
                p.closePath()
    elif 0x2580 <= c <= 0x259F:
        if c == 0x2580:
            box(0, Y, W, U)
        elif c <= 0x2588:
            box(0, D, W, D + H * (c - 0x2580) / 8)
        elif c <= 0x258F:
            box(0, D, W * (0x2590 - c) / 8, U)
        elif c == 0x2590:
            box(X, D, W, U)
        elif c <= 0x2593:
            for i in range(4):
                for j in range(8):
                    if ((0, 2), (3, 1))[i % 2][j % 2] < c - 0x2590:
                        box(
                            W * i / 4,
                            D + H * j / 8,
                            W * (i + 1) / 4,
                            D + H * (j + 1) / 8,
                        )
        elif c == 0x2594:
            box(0, U - H / 8, W, U)
        elif c == 0x2595:
            box(7 * W / 8, D, W, U)
        else:
            quadrants = [4, 8, 1, 13, 9, 7, 11, 2, 6, 14][c - 0x2596]
            for i in range(4):
                if quadrants & (1 << i):
                    box(
                        X * (i % 2),
                        Y if i < 2 else D,
                        X * (1 + i % 2),
                        U if i < 2 else Y,
                    )
    else:
        name = unicodedata.name(chr(c)).removeprefix("BOX DRAWINGS ")
        if "DIAGONAL" in name:
            for slope in (
                [1, -1] if "CROSS" in name else [1 if "UPPER RIGHT" in name else -1]
            ):
                pts = [
                    (0, D),
                    (half, D),
                    (W, U - 2 * half),
                    (W, U),
                    (W - half, U),
                    (0, D + 2 * half),
                ]
                shape([(x if slope == 1 else W - x, y) for x, y in pts])
        elif "DASH" in name:
            count = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[name.split()[1]]
            t = half * (2 if "HEAVY" in name else 1)
            for i in range(count):
                if "VERTICAL" in name:
                    box(
                        X - t,
                        D + H * (i + 0.14) / count,
                        X + t,
                        D + H * (i + 0.86) / count,
                    )
                else:
                    box(W * (i + 0.12) / count, Y - t, W * (i + 0.88) / count, Y + t)
        elif "ARC" in name:
            sx = 1 if "RIGHT" in name else -1
            sy = 1 if "UP" in name else -1

            def at(a, b):
                return (X + sx * a, Y + sy * b)

            t = half
            r = 213
            v = U - Y
            p.moveTo(at(300, t))
            p.lineTo(at(r, t))
            p.qCurveTo(at(t, t), at(t, r))
            p.lineTo(at(t, v))
            p.lineTo(at(-t, v))
            p.lineTo(at(-t, r))
            p.qCurveTo(at(-t, -t), at(r, -t))
            p.lineTo(at(300, -t))
            p.closePath()
        else:
            styles = {"LIGHT": half, "HEAVY": half + 37, "SINGLE": half, "DOUBLE": 34}
            arms = {}
            for clause in name.split(" AND "):
                tokens = clause.split()
                style = next((x for x in tokens if x in styles), name.split()[0])
                assert style in styles, name
                for word in tokens:
                    for side in {
                        "VERTICAL": "UD",
                        "HORIZONTAL": "LR",
                        "UP": "U",
                        "DOWN": "D",
                        "LEFT": "L",
                        "RIGHT": "R",
                    }.get(word, ""):
                        arms[side] = style
            for side, style in arms.items():
                horiz = side in "LR"
                pos = 1 if side in "UR" else -1
                cross = "DU" if horiz else "LR"
                t = styles[style]
                gap = 96
                for offset in [-gap, gap] if style == "DOUBLE" else [0]:
                    # A double elbow turns the inner and outer rails separately.
                    if "DOUBLE" in [arms.get(s) for s in cross]:
                        if offset and arms.get(cross[int(offset > 0)]) == "DOUBLE":
                            start = gap - 34
                        elif offset and len(arms) == 3:
                            start = 0
                        else:
                            start = -gap - 34
                    else:
                        start = -max(
                            [styles[arms[s]] for s in cross if s in arms] + [0]
                        )
                    if horiz:
                        box(
                            X + pos * start,
                            Y + offset - t,
                            W if pos == 1 else 0,
                            Y + offset + t,
                        )
                    else:
                        box(
                            X + offset - t,
                            Y + pos * start,
                            X + offset + t,
                            U if pos == 1 else D,
                        )
    g = p.glyph()
    if g.numberOfContours > 1:
        g.flags[0] |= 64
    return g


def symbols():
    from variable import trim_retraces

    source = root / "vendor/SymbolsNerdFontMono-Regular.ttf"
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == "fe471e538392f51910faab985fa8e192a39dd3426125edd15b71b3680df0e749"
    )
    src = TTFont(source, checkChecksums=2)
    table = src["glyf"]
    result = {}
    for cp, n in sorted(src.getBestCmap().items()):
        g = table[n]
        assert not g.isComposite()
        g.removeHinting()
        if g.numberOfContours:
            # Some upstream boxes are padded by a unit. Scale the actual
            # coordinates or we miss the boundary that triggers grid fitting.
            g.recalcBounds(table)
            if 0xE0B0 <= cp <= 0xE0D7:
                # Preserve offsets for Powerline motifs; align dividers to the outside edges.
                l = min(g.xMin, 0)
                r = max(g.xMax, 2048)
                if cp <= 0xE0BF or cp in (0xE0D6, 0xE0D7):
                    l, r = g.xMin, g.xMax
                sx, sy = W / (r - l), H / (g.yMax - g.yMin)
                dx, dy = -l * sx, D - g.yMin * sy
            else:
                # Keep the symbol square, centred optically on lower-case text.
                sx = sy = min(565 / 2048, 592 / (g.xMax - g.xMin))
                dx = X - 1024 * sx
                dy = 338 - 614 * sy
                dx = max(2 - g.xMin * sx, min(dx, W - 2 - g.xMax * sx))
            g.coordinates = GlyphCoordinates(
                (round(x * sx + dx), round(y * sy + dy)) for x, y in g.coordinates
            )
            trim_retraces(g)
            g.recalcBounds(table)
            assert 0 <= g.xMin < g.xMax <= W and D <= g.yMin < g.yMax <= U, (
                n,
                g.__dict__.keys(),
            )
        else:
            assert cp == 0xEC03
        result[cp] = g
    assert len(result) == 10624
    return result


def patch(f, styles):
    icons = symbols()
    weight = f["OS/2"].usWeightClass
    assert f["post"].isFixedPitch and {m[0] for m in f["hmtx"].metrics.values()} == {W}
    assert (f["hhea"].ascent, f["hhea"].descent, f["hhea"].lineGap) == (U, D, 0)
    cmap = f.getBestCmap().copy()
    for style in styles:
        style["replace"] = {
            cmap[ord(c)]: cmap.pop(ord(temp)) for c, temp in style["map"].items()
        }
    glyphs = f["glyf"]
    metrics = f["hmtx"].metrics
    cells = chain(range(0x2500, 0x25A0), range(0x2800, 0x2900))
    for cp, g in chain(((k, cell(k, weight)) for k in cells), icons.items()):
        assert cp not in cmap
        key = f"sym{cp:05X}"
        assert key not in glyphs
        if cp not in icons:
            g.recalcBounds(glyphs)
        cmap[cp] = key
        glyphs[key] = g
        metrics[key] = (W, g.xMin if g.numberOfContours else 0)
    f.setGlyphOrder(glyphs.glyphOrder)
    FontBuilder(font=f).setupCharacterMap(cmap)
    f["cmap"].tables.append(buildCmapSubTable(cmap, 12, 0, 4))
    # Merge before grid fitting. Autohinting each half leaves grey seams.
    rails = [cmap[cp] for cp in range(0x2500, 0x25A0)]
    removeOverlaps(f, rails)
    dividers = {cmap[cp] for cp in icons if 0xE0B0 <= cp <= 0xE0D7}
    rails.extend(sorted(dividers))
    f["fpgm"] = newTable("fpgm")
    f["fpgm"].program = Program()
    # The ascent and descent round outwards separately. Cue fits the width.
    f["fpgm"].program.fromAssembly(
        [
            "PUSHB[ ] 0 FDEF[ ] SVTCA[0] RUTG[ ] MDAP[1] ENDF[ ]",
        ]
    )
    f["maxp"].maxFunctionDefs = 1
    for key in rails:
        g = glyphs[key]
        g.program.fromAssembly(
            [
                f"PUSHW[ ] {i} 0 CALL[ ]"
                for i, (_, y) in enumerate(g.coordinates)
                if y in (D, U)
            ]
        )
    os2 = f["OS/2"]
    os2.usLastCharIndex = 65535
    os2.recalcUnicodeRanges(f)
    os2.recalcCodePageRanges(f)
    names = f["name"]
    for idx, s in {
        0: "Copyright 2026 The Keelturn Mono Project Authors. Nerd Fonts symbols copyright (c) 2014 Ryan L McIntyre, (c) 2016 Ryan McIntyre and their respective authors.",
        8: "Keelturn Mono Project",
        11: "https://github.com/thesammykins/Keelturn-Mono",
        13: "SIL Open Font License, Version 1.1. See bundled third-party notices for symbol credits and licenses.",
        14: "https://openfontlicense.org/",
    }.items():
        names.setName(s, idx, 3, 1, 1033)
    return {cmap[cp] for cp in icons}, dividers
