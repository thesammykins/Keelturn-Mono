![Keelturn Mono. A variable monospace with weights from 100 to 900, widths from 60 to 100 per cent and slant to 16 degrees.](specimen/keelturn.png)

**[Download the variable TTF](https://github.com/thesammykins/Keelturn-Mono/raw/refs/heads/main/fonts/KeelturnMono-VF.ttf)** · [Static fonts](fonts/static) · [Web font](fonts/KeelturnMono-VF.woff2) · [Character sheets](#character-sheets) · [Build from source](BUILD.md)

Keelturn Mono is a typeface for terminals and code. The zero has a dot, the lower-case `l` turns out at the foot and the capital `I` has a bar at each end. You can change all three axes without losing the column under your cursor. The Nerd Fonts symbols are in the font itself.

![An xterm session in Keelturn Mono at 18 pt. A Python function rotates a list of easily confused characters. The output, Powerline prompt and box below it all use the same font.](proof/xterm.png)

## Choose a cut

Install **Keelturn Mono** from the variable TTF and restart the app. Start at Regular, full width. For a little more ink on a dark background, try weight 450. To fit another column of code alongside the first, try 90% width. Keep the same width for bold and regular text.

If the terminal only offers a family name and a bold switch, install these four files together and select **Keelturn Mono Static**. The italic cuts use the full 16° oblique. Both families include the same symbols and OpenType features.

| | Upright | Oblique |
| :--- | :--- | :--- |
| 400 | [Regular](fonts/static/KeelturnMonoStatic-Regular.ttf) | [Italic](fonts/static/KeelturnMonoStatic-Italic.ttf) |
| 700 | [Bold](fonts/static/KeelturnMonoStatic-Bold.ttf) | [Bold Italic](fonts/static/KeelturnMonoStatic-BoldItalic.ttf) |

![The same five characters Ag0{} change weight, width and slant independently.](specimen/axes.png)

The variable files have **120 named cuts**. Pick one or set any value in between. Weight (`wght`) runs from 100 to 900, width (`wdth`) from 60 to 100 and slant (`slnt`) from −16 to 0. Each cell is 0.6 em at full width. Symbols stay upright and tall letters lean less where a full tilt would clip them.

<details>
<summary><strong>VS Code</strong> · set the editor and terminal independently</summary>

```json
{
  "editor.fontFamily": "'Keelturn Mono', monospace",
  "editor.fontSize": 16,
  "editor.fontWeight": "450",
  "editor.fontVariations": true,
  "editor.fontLigatures": "'ss01', 'ss05'",
  "terminal.integrated.fontFamily": "'Keelturn Mono Static', monospace"
}
```

This uses a slashed zero and a crossed seven in the editor. If you installed only the variable file, use `Keelturn Mono` for the terminal too.

</details>

<details>
<summary><strong>Web</strong> · serve one WOFF2 for the whole family</summary>

```css
@font-face {
  font-family: "Keelturn Mono";
  src: url("./fonts/KeelturnMono-VF.woff2") format("woff2");
  font-weight: 100 900;
  font-stretch: 60% 100%;
  font-style: oblique 0deg 16deg;
  font-display: swap;
}

pre, code, kbd, samp {
  font-family: "Keelturn Mono", monospace;
  font-weight: 450;
  font-stretch: 90%;
  font-synthesis: none;
}

code em { font-style: oblique 7deg; }
```

CSS uses a positive angle for a right lean. At the OpenType level the same setting is `"slnt" -7`. The [Chromium capture](proof/chromium.png) shows the underlying axis values.

</details>

## Keep the cursor on the code

By default `->` is a hyphen and a greater-than sign. Turn on `dlig` to draw one continuous arrow across the two cells. The input stays the same and each character keeps its advance. Leave it off in terminals that clip drawings to a single cell.

![Nine optional joins, with their literal forms above: two-way arrow, triple equals, long right and left arrows, long and short implications, short right and left arrows and equality.](specimen/operators.png)

## Choose the letterforms

The 20 stylistic sets include 60 alternate drawings. `ss07` changes the `a` in both `data` and `kąt`. `ss08` gives `g` a second storey. Pick at most one zero style: dotted by default, slashed (`zero` or `ss01`), plain (`ss02`) or barred (`ss03`).

![A side-by-side key to all 20 stylistic sets, showing the default and alternate characters.](specimen/sets.png)

## Character sheets

Every sheet comes from the variable TTF at Regular. Open a sheet at full size to read the hexadecimal code points. You can also [search the 11,561 entries by name](specimen/index.tsv) or [jump to a range](specimen/README.md). Use a fallback for scripts outside this set.

<details open>
<summary><strong>Letters, numerals and notation</strong> · 521 characters</summary>

![Latin letters and accents, selected Greek letters, digits, punctuation, currencies, arrows and mathematical signs](specimen/text.png)

</details>

<details>
<summary><strong>Terminal grid</strong> · 128 box drawings, 32 blocks and 256 Braille patterns</summary>

![Box drawing, block elements and all eight-dot Braille patterns](specimen/grid.png)

</details>

<details>
<summary><strong>Nerd Fonts</strong> · U+23FB to U+EB7D</summary>

![U+23FB to U+E62A](specimen/symbols-01.png)
![U+E62B to U+E86E](specimen/symbols-02.png)
![U+E86F to U+EB7D](specimen/symbols-03.png)

</details>

<details>
<summary><strong>Nerd Fonts</strong> · U+EB7E to U+F229</summary>

![U+EB7E to U+EDF9](specimen/symbols-04.png)
![U+EDFA to U+F029](specimen/symbols-05.png)
![U+F02A to U+F229](specimen/symbols-06.png)

</details>

<details>
<summary><strong>Nerd Fonts</strong> · U+F22A to U+F0370</summary>

![U+F22A to U+F4A3](specimen/symbols-07.png)
![U+F4A4 to U+F0170](specimen/symbols-08.png)
![U+F0171 to U+F0370](specimen/symbols-09.png)

</details>

<details>
<summary><strong>Nerd Fonts</strong> · U+F0371 to U+F0970</summary>

![U+F0371 to U+F0570](specimen/symbols-10.png)
![U+F0571 to U+F0770](specimen/symbols-11.png)
![U+F0771 to U+F0970](specimen/symbols-12.png)

</details>

<details>
<summary><strong>Nerd Fonts</strong> · U+F0971 to U+F0F70</summary>

![U+F0971 to U+F0B70](specimen/symbols-13.png)
![U+F0B71 to U+F0D70](specimen/symbols-14.png)
![U+F0D71 to U+F0F70](specimen/symbols-15.png)

</details>

<details>
<summary><strong>Nerd Fonts</strong> · U+F0F71 to U+F1570</summary>

![U+F0F71 to U+F1170](specimen/symbols-16.png)
![U+F1171 to U+F1370](specimen/symbols-17.png)
![U+F1371 to U+F1570](specimen/symbols-18.png)

</details>

<details>
<summary><strong>Nerd Fonts</strong> · U+F1571 to U+F1AF0</summary>

![U+F1571 to U+F1770](specimen/symbols-19.png)
![U+F1771 to U+F1970](specimen/symbols-20.png)
![U+F1971 to U+F1AF0](specimen/symbols-21.png)

</details>

## When a pixel matters

At 13 px, a dot can be separate from the walls of a zero and still be hard to see. In 1.001 the zero has straighter sides and the dot holds more ink at a slant. The tilde has a deeper wave to distinguish it from a hyphen.

The [build](BUILD.md) compares 38 pairs at every whole pixel size from 12 to 48 px across 349 combinations of weight, width and slant. That includes the spaces between presets. An early `ą` grew a second opening at weight 425, width 70 and slant −16°. Neither neighbouring preset showed it.

Check your own renderer at the size you use. At four pixels across, a zero cannot fit two walls, two gaps and a dot. Widen the cell or pick the slashed zero. If something else looks off, [report it](https://github.com/thesammykins/Keelturn-Mono/issues/new?template=font.yml) with the text, a PNG at native scale and a comparison that shows what changed.

## Who made the font

Sammykins Inc publishes Keelturn Mono under the [SIL Open Font License 1.1](LICENSE). AI agents generated all the original lettering and artwork with [Cue](https://github.com/thesammykins/cue). People directed and reviewed the work. No human drew or manually adjusted those outlines.

The 10,624 mappings from [Nerd Fonts 3.5.1](notices/README.md) are third-party artwork. Keep the [notices](notices/) with redistributed copies. Each font contains the credits and version. To check an exact download, compare its SHA-256 with the [build record](proof/build.json) from the same revision.
