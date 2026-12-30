# Building Keelturn Mono

Use the checked-in [font files](fonts/) to install Keelturn. The build is for changing the drawings or reproducing the [proof record](proof/build.json). It runs locally and uses the [pinned symbol face](notices/README.md) without downloading fonts.

## Build into a new directory

The reference build used Linux, Python 3.13, Node 26, FreeType, [OpenType Sanitizer](https://github.com/khaledhosny/ots) 8.2.1 and [agent-browser](https://github.com/vercel-labs/agent-browser) 0.38.1 with Chromium 159. Put `node`, `ots-sanitize`, `agent-browser` and `unzip` on your path. Pillow needs FreeType and libraqm for the specimen. Run the following from the root of a fresh checkout:

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
agent-browser install
git clone https://github.com/thesammykins/cue.git build/cue
git -C build/cue checkout --detach 85aa5b26644f2803272ba3be4514d13d383acdad
python tools/build.py build/cue build/candidate
python tools/specimen.py build/candidate
diff -ru fonts build/candidate/fonts
diff -ru specimen build/candidate/specimen
```

Keep assertions on. Use a new output directory for each attempt. If Chromium reports that its socket path is too long, set `TMPDIR` to a shorter writable directory. The last two commands compare an unchanged build with this checkout. Different rasterisers can change the PNGs. Inspect any difference before replacing files.

The build stages the release files privately. Only a successful build writes `build/candidate/fonts` and `build/candidate/proof.json`. `review/res/font` contains intermediate Cue inspection faces with temporary character assignments. **Do not install or distribute those intermediate files.**

## Edit the source that owns the drawing

| Change | Where to work |
| --- | --- |
| Core letterforms, advances, openings and ink bounds | [Cue master](sources/keelturn.json) |
| Accents, related forms, notation and stylistic sets | [Companion drawings](sources/expand.mjs) |
| Box drawing, block fills, Braille and symbol fitting | [Terminal drawings](tools/draw.py) |
| Optional operators and OpenType features | [Shaping rules](tools/settings.py) |
| Variable interpolation, hinting or a defect that could affect other fonts | [Cue](https://github.com/thesammykins/cue/tree/85aa5b26644f2803272ba3be4514d13d383acdad/.agents/skills/authoring-cue) |

For a quick geometry check, expand the sources first. This puts every alternate through the same checks as the default letters.

```sh
mkdir -p build/drawing
node sources/master.mjs build/drawing
node build/cue/.agents/skills/authoring-cue/scripts/cli.js check build/drawing/project.json
node build/cue/.agents/skills/authoring-cue/scripts/cli.js build build/drawing/project.json build/inspection
```

The last command deliberately omits the existing inspection. Cue stops on unresolved findings and names the diagnostics directory. Compare the exact size and weight with the enlarged outline and another renderer. Fix defects in the source. For intended geometry, record the observation and measurement using the [proofing guide](https://github.com/thesammykins/cue/blob/85aa5b26644f2803272ba3be4514d13d383acdad/.agents/skills/authoring-cue/references/proofing.md). Replace [the inspection record](sources/inspection.json) only after reviewing the new revision. Never reuse a finding by copying its reason to a new drawing.

## What the checks measure

The Chromium pass compares the pen, editable vectors and static output at nine scales. Then Cue builds compatible masters at 100, 400 and 900. It checks the variable TTF at 349 positions, including intermediate weights and fractional pitches. HarfBuzz measures advances and cursor stops. FreeType checks the large outlines and runs the hint programs at 12 through 48 px. The full character map runs at five locations at those reading sizes.

At each of the 349 positions and 37 sizes, Cue compares 38 pairs such as `0O` and `-~`. The difference must cover at least half a pixel and 10% of the combined ink in full-width upright Regular and Bold, or 4% elsewhere. The `closest` entries in the proof record give the exact cut and size to inspect. These numbers measure ink, not reading speed.

In cells at least five pixels wide, the dot in `0` must stay separate and reach 60% coverage in at least one pixel. Cue also checks light hinting and unhinted rendering in full-width upright Regular and Bold. In narrower cells, try the slashed zero.

[The family check](tools/inspect_family.py) sanitises all six outputs, shapes the text and alternates, verifies the code points against the sources and renders each mapping at 16, 32 and 96 px. Four positions intentionally have no ink: space, no-break space, Braille blank and the upstream empty symbol U+EC03. The [sheet generator](tools/specimen.py) rejects missing or repeated entries and any sample that falls back to a different font.

The family check reads back the version, unique ID, publisher, designer, description, URLs and licence from each output. Keep the AI disclosure and third-party credits accurate in `sources/keelturn.json`. Anyone can edit font metadata. To verify a file, use its SHA-256 from a trusted copy of the proof record for that revision.

For a separate audit, install FontBakery 1.1.0 in its own environment and run `fontbakery check-universal --skip-network` once on the variable TTF and once on the four static TTFs together. The 1.001 audit reported no errors or failures. Review the warnings rather than treating that as a visual verdict:

- The symbol repertoire increases file size. The fonts store one shared advance and use compact `post` format 3. Look up symbol names in the [index](specimen/index.tsv).
- The axes interpolate without an `avar` remapping table. Slanted outlines fit within their cell. The resulting lean can vary by letter.
- The carons on `ď Ľ ľ ť` are drawn directly. The circled plus touches its ring and `╢ ╟ ╧ ╤` use joined outlines. Their contour counts differ from some reference fonts.
- FontBakery compares segment endpoints. In the symbol artwork, distinct arcs can have the same endpoints. Compare the control points and the rendered ink before removing an edge.

## Check in the target application

Compare `0O 1Il| 5S 8B 2Z rn m`, `ą ĥ ĵ Ů`, the box joins and your prompt with a known-good cut. Test default and narrow widths, both slant extremes, the failing location and a neighbour. Use the [xterm](proof/xterm.png) and [Chromium](proof/chromium.png) captures as references. A terminal can choose its own box drawings, ignore hints or clip multi-cell operators.

For a change, include before and after PNGs at native size, a magnified crop for pixel defects, the settings, the new proof record and the control result. Regenerate the full specimen and index. Update the appropriate [notices](notices/) for any source change that brings in other artwork.
