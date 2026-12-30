// Give alternates temporary addresses for the same checks as the default
// letters. The assembler unmaps these before installing the symbol cmap.
import {readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {expand} from './expand.mjs';

const base = JSON.parse(readFileSync(new URL('keelturn.json', import.meta.url)));
const sets = expand(base);
const folder = process.argv[2];
let slot = 0xe000;
const styles = sets.map(({name, glyphs}, index) => {
  const tag = `ss${String(index + 1).padStart(2, '0')}`;
  const map = {};
  for (const [c, drawing] of Object.entries(glyphs)) {
    const key = String.fromCodePoint(slot++);
    if (key in base.glyphs || !(c in base.glyphs) || base.glyphs[c].d === drawing.d)
      throw new Error(`Invalid ${tag} alternate for ${c}`);
    base.glyphs[key] = drawing;
    map[c] = key;
  }
  return {tag, name, map};
});
writeFileSync(join(folder, 'styles.json'), JSON.stringify(styles, null, 2) + '\n');
writeFileSync(join(folder, 'project.json'), JSON.stringify(base, null, 2) + '\n');
