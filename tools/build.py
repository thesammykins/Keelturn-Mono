"""Build the installable family from the reviewed Cue project and its symbol source."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.varLib.instancer import instantiateVariableFont
from settings import features

ROOT = Path(__file__).resolve().parents[1]
STYLES = {
    "Regular": (400, 0),
    "Bold": (700, 0),
    "Italic": (400, -16),
    "Bold Italic": (700, -16),
}


def formats(vf, text_count):
    from variable import fit_cells, trim_retraces

    web = TTFont(vf, recalcTimestamp=False)
    web.flavor = "woff2"
    web.save(vf.with_suffix(".woff2"))
    folder = vf.parent / "static"
    folder.mkdir()
    for style, (weight, slant) in STYLES.items():
        font = TTFont(vf, recalcTimestamp=False)
        instantiateVariableFont(
            font, {"wght": weight, "wdth": 100, "slnt": slant}, inplace=True
        )
        # The zero has three disjoint contours. Preserve its optical hints
        # along with the native grid instructions on terminal drawings.
        letters = font.getGlyphOrder()[: text_count + 1]
        letters.remove(font.getBestCmap()[ord("0")])
        removeOverlaps(font, letters)
        for key in letters:
            glyph = font["glyf"][key]
            if glyph.numberOfContours:
                trim_retraces(glyph)
                glyph.recalcBounds(font["glyf"])
                font["hmtx"][key] = (font["hmtx"][key][0], glyph.xMin)
        fit_cells(font, letters)
        bold = weight == 700
        # A font manager may see the variable and static files together.
        family = "Keelturn Mono Static"
        name = family.replace(" ", "") + "-" + style.replace(" ", "")
        identity = font["name"].getDebugName(3).rsplit(";", 1)[0]
        for index, value in {
            1: family,
            2: style,
            3: identity + ";" + name,
            4: family + " " + style,
            6: name,
            16: family,
            17: style,
        }.items():
            font["name"].setName(value, index, 3, 1, 1033)
        # The builder reuses name IDs. Finalise the style before resolving
        # "Regular", or an italic can end up with a weight named "Italic".
        buildStatTable(
            font,
            [
                {
                    "tag": "wght",
                    "name": "Weight",
                    "values": [
                        {"value": 700, "name": "Bold"}
                        if bold
                        else {
                            "value": 400,
                            "name": "Regular",
                            "flags": 2,
                            "linkedValue": 700,
                        }
                    ],
                },
                {
                    "tag": "ital",
                    "name": "Italic",
                    "values": [
                        {"value": 1, "name": "Italic"}
                        if slant
                        else {"value": 0, "name": "Roman", "flags": 2, "linkedValue": 1}
                    ],
                },
            ],
            macNames=False,
        )
        font["head"].macStyle = int(bold) + (2 if slant else 0)
        font["OS/2"].fsSelection = (
            128
            | (32 if bold else 0)
            | (1 if slant else 0)
            | (64 if style == "Regular" else 0)
        )
        font["OS/2"].panose.bWeight = weight // 100 + 1
        font["post"].italicAngle = slant
        font["hhea"].caretSlopeRise = 1000 if slant else 1
        font["hhea"].caretSlopeRun = 287 if slant else 0
        font.save(folder / (name + ".ttf"))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python without -O. The build checks the generated files.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path, help="Cue checkout")
    parser.add_argument("out", type=Path, help="New output directory")
    args = parser.parse_args()
    scripts = args.cue.resolve() / ".agents/skills/authoring-cue/scripts"
    sys.path.insert(0, str(scripts))
    from inspect_family import inspect
    from variable import publish

    args.out.mkdir(parents=True)
    work = args.out.resolve()
    subprocess.run(["node", ROOT / "sources/master.mjs", work], check=True)
    source = work / "project.json"
    subprocess.run(
        [
            "node",
            scripts / "cli.js",
            "build",
            source,
            work / "review",
            "--inspection",
            ROOT / "sources/inspection.json",
        ],
        check=True,
    )
    with TemporaryDirectory(dir=work) as tmp:
        folder = Path(tmp) / "fonts"
        folder.mkdir()
        vf = folder / "KeelturnMono-VF.ttf"
        report = publish(work / "review", vf, lambda f, t: features(f, t, work))
        formats(vf, len(json.loads(source.read_bytes())["glyphs"]))
        report.update(inspect(folder, work))
        folder.rename(work / "fonts")
        (work / "proof.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n"
        )
        print(json.dumps(report))
