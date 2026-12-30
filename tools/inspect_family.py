"""Inspect the installable files, after shaping features and symbols are in place."""

import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import ImageFont
from settings import OPERATORS


def shape(font, text, pitch, features=None):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction, buf.script = "ltr", "Latn"
    hb.shape(font, buf, features)
    assert [g.cluster for g in buf.glyph_infos] == list(range(len(text))), text
    assert {
        (p.x_advance, p.y_advance, p.x_offset, p.y_offset) for p in buf.glyph_positions
    } == {(pitch, 0, 0, 0)}
    return [g.codepoint for g in buf.glyph_infos]


def inspect(folder, work):
    from quality import check_publication

    if not __debug__:
        raise ValueError("Run the build without -O")
    project = json.loads((work / "project.json").read_bytes())
    drawings = project["glyphs"]
    styles = json.loads((work / "styles.json").read_bytes())
    ids = {c: i for i, c in enumerate(sorted(drawings), 1)}
    alternate = {c for style in styles for c in style["map"].values()}
    text = {ord(c) for c in drawings.keys() - alternate}
    symbols = TTFont(
        Path(__file__).resolve().parents[1]
        / "sources/vendor/SymbolsNerdFontMono-Regular.ttf"
    )
    points = sorted(
        text
        | set(symbols.getBestCmap())
        | set(range(0x2500, 0x25A0))
        | set(range(0x2800, 0x2900))
    )
    assert len(points) == len(text) + 10624 + 416
    assert len(alternate) == sum(len(s["map"]) for s in styles)
    blanks = {32, 160, 0x2800, 0xEC03}
    files = sorted(folder.rglob("*.ttf")) + sorted(folder.glob("*.woff2"))
    assert len(files) == 6
    hashes = {}
    install_names = set()
    rasters = 0
    rails = 0
    for file in files:
        hashes[file.relative_to(folder).as_posix()] = hashlib.sha256(
            file.read_bytes()
        ).hexdigest()
        with TemporaryDirectory() as tmp:
            subprocess.run(
                ["ots-sanitize", file, Path(tmp) / "out.ttf"],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            if file.suffix == ".woff2":
                font = TTFont(file)
                font.flavor = None
                ttf = Path(tmp) / "web.ttf"
                font.save(ttf)
            else:
                ttf = file
            f = TTFont(ttf, checkChecksums=2)
            check_publication(f, project)
            variable = "fvar" in f
            names = f["name"]
            family = "Keelturn Mono" if variable else "Keelturn Mono Static"
            assert names.getDebugName(16) == names.getDebugName(1) == family
            if file.suffix == ".ttf":
                keys = {names.getDebugName(6)}
                if variable:
                    keys.update(
                        names.getDebugName(i.postscriptNameID)
                        for i in f["fvar"].instances
                    )
                else:
                    stat = f["STAT"].table
                    for entry in stat.AxisValueArray.AxisValue:
                        tag = stat.DesignAxisRecord.Axis[entry.AxisIndex].AxisTag
                        if tag == "wght":
                            assert names.getDebugName(entry.ValueNameID) == (
                                "Bold" if entry.Value == 700 else "Regular"
                            )
                assert not install_names.intersection(keys), file
                install_names.update(keys)
            assert f["post"].isFixedPitch and f["OS/2"].panose.bProportion == 9
            assert {a for a, _ in f["hmtx"].metrics.values()} == {600}
            assert set(f.getBestCmap()) == set(points)
            assert (
                f["maxp"].numGlyphs == len(points) + len(alternate) + len(OPERATORS) + 2
            )
            for table in f["cmap"].tables:
                if table.isUnicode():
                    assert sorted(table.cmap) == [
                        c for c in points if c < 65536 or table.format == 12
                    ]
            for cp in range(0x2801, 0x2900):
                assert (
                    f["glyf"][f.getBestCmap()[cp]].numberOfContours
                    == (cp - 0x2800).bit_count()
                )
            shaper = hb.Font(hb.Face(ttf.read_bytes()))
            assert variable == ("-VF" in file.name)
            for w, d, s in (
                [(400, 100, 0), (100, 60, -16), (900, 60, -16), (535, 85, -9)]
                if variable
                else [(400, 100, 0)]
            ):
                pitch = 6 * d
                if variable:
                    shaper.set_variations({"wght": w, "wdth": d, "slnt": s})
                for j in range(0, len(points), 256):
                    cps = points[j : j + 256]
                    assert shape(shaper, "".join(map(chr, cps)), pitch) == [
                        f.getGlyphID(f.getBestCmap()[c]) for c in cps
                    ]
                for cp in points:
                    ext = shaper.get_glyph_extents(shaper.get_nominal_glyph(cp))
                    if cp not in blanks:
                        assert (
                            0 <= ext.x_bearing < ext.x_bearing + ext.width <= pitch
                            and -280
                            <= ext.y_bearing + ext.height
                            < ext.y_bearing
                            <= 1010
                        ), (file.name, hex(cp), w, d, s, ext)
                for style in styles:
                    for a, b in style["map"].items():
                        assert shape(shaper, a, pitch) == [ids[a]]
                        assert shape(shaper, a, pitch, {style["tag"]: True}) == [
                            ids[b]
                        ], (file, style["tag"], a)
                assert shape(shaper, "0", pitch, {"zero": True}) == [
                    ids[styles[0]["map"]["0"]]
                ]
                for code in OPERATORS:
                    assert shape(shaper, code, pitch) == [ids[c] for c in code]
                    joined = shape(shaper, code, pitch, {"dlig": True})
                    assert shaper.get_glyph_extents(joined[0]).width > pitch * (
                        len(code) - 1
                    )
                    assert all(
                        g and not shaper.get_glyph_extents(g).width for g in joined[1:]
                    )
                for px in [*range(12, 49), 64, 96, 128, 256]:
                    face = ImageFont.truetype(
                        ttf, px, layout_engine=ImageFont.Layout.BASIC
                    )
                    if variable:
                        face.set_variation_by_axes([w, d, s])
                    if px in (16, 32, 96):
                        empty = {
                            c
                            for c in points
                            if not face.getmask(chr(c), mode="L").getbbox()
                        }
                        assert empty == blanks, (
                            file.name,
                            px,
                            [hex(c) for c in sorted(empty ^ blanks)[:10]],
                        )
                        rasters += len(points)
                    up, down = face.getmetrics()
                    for ch in "│┃║█─━═":
                        m, (x, y) = face.getmask2(ch, mode="L", anchor="ls")
                        left, top, right, bottom = m.getbbox()
                        if ch in "│┃║█":
                            assert (y + top, y + bottom) == (-up, down), (
                                file.name,
                                px,
                                ch,
                                "row gap",
                            )
                            rails += 1
                        if ch in "─━═█":
                            assert (x + left, x + right) == (0, face.getlength("0")), (
                                file.name,
                                px,
                                ch,
                                "pitch",
                            )
                            for row in range(top, bottom):
                                i = row * m.size[0]
                                assert all(
                                    m[i + j] == m[i + left] for j in range(left, right)
                                ), (file.name, px, ch, "uneven line")
                            rails += 1
        print(file.name, "checked", flush=True)
    return {
        "files": hashes,
        "mappings": len(points),
        "alternates": len(alternate),
        "mappingRasters": rasters,
        "railChecks": rails,
    }
