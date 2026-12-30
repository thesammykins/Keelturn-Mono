// Keelturn Mono · companion drawings for the 233-character Cue master.
// Coordinates are in the original 600-unit cell, with y increasing downwards.
// The numerals, accents and operators share the master's original drawing rails.

const paths = (...rows) => rows.join('\n');
const map = (d, fx, fy) => d.replace(/(-?\d+) (-?\d+)/g,
  (_, x, y) => `${Math.round(fx(+x))} ${Math.round(fy(+y))}`);
const move = (d, dx, dy) => map(d, x => x + dx, y => y + dy);
const mirror = d => map(d, x => 600 - x, y => y);
const flip = (d, axis = 424) => map(d, x => x, y => 2 * axis - y);
const turn = (d, axis) => mirror(flip(d, axis));
const glyph = (d, holes = 0, parts = 1) => ({
  advance: 600, d, check: { parts, holes, bounds: [8, -264, 592, 976] },
});

export function expand(project) {
  const g = project.glyphs;
  const put = (ch, d, holes, parts) => {
    if (Object.hasOwn(g, ch)) throw Error(`Keelturn already has ${ch}`);
    g[ch] = glyph(d, holes, parts);
  };
  const pair = (chars, d, holes, parts, reflect = mirror) => {
    put(chars[0], d, holes, parts);
    put(chars[1], reflect(d), holes, parts);
  };
  const lastPen = ch => g[ch].d.split('\n').at(-1);

  // A few outward-facing tips have a particularly wide cut. Pull them in
  // slightly on new composites to leave the extrapolated heavy master room.
  const bodies = {
    A: g.A.d.replace('91 676', '99 676').replace('509 676', '501 676'),
    S: g.S.d.replace('148 661 99 608', '155 661 114 615'),
    Y: g.Y.d.replace('97 69', '109 69').replace('503 69', '491 69'),
    K: g.K.d.replace('495 670', '489 670'),
    R: g.R.d.replace('495 674', '489 674'),
    i: g['ı'].d, j: g.j.d.split('\n')[0],
  };

  // Marks above capitals are flatter than those at the x-height. Use the
  // existing carons, acutes and circumflexes; keep the i and j dotless below.
  const dot = '1.081 M300 -154';
  const dotLow = '1.16 M300 -8';
  const breve = '.786 M152 -193 C171 -137 226 -107 300 -107 C374 -107 429 -137 448 -193';
  const breveLow = '.843 M146 -75 C166 2 219 35 300 35 C381 35 434 2 454 -75';
  const doubleAcute = '.747 M256 -193 L154 -120 M491 -193 L389 -120';
  const doubleAcuteLow = '.812 M249 -79 L147 35 M483 -79 L381 35';
  const accents = [
    ['ĂĔĞĬŎŬ', 'ăĕğĭŏŭ', breve, breveLow],
    ['ĆŃŔŚŹ', 'ćńŕśź', lastPen('Á'), lastPen('á')],
    ['ĈĜĤĴŜŴŶ', 'ĉĝŝŵŷ', lastPen('Â'), lastPen('â')],
    ['ĊĖĠİŻ', 'ċėġż', dot, dotLow],
    ['ĎĚŇŘŤ', 'ěňř', lastPen('Č'), lastPen('č')],
    ['ĨŨ', 'ĩũ', lastPen('Ã'), lastPen('ã')],
    ['ŐŰ', 'őű', doubleAcute, doubleAcuteLow, 2],
  ];
  for (const [caps, small, high, low, count = 1] of accents) {
    for (const ch of caps + small) {
      const base = ch.normalize('NFD')[0];
      const body = bodies[base] ?? g[base].d;
      const dx = ({ i: 15, J: 16, r: -15 })[base] ?? 0;
      put(ch, paths(body, move(caps.includes(ch) ? high : low, dx, 0)), g[base].check.holes, 1 + count);
    }
  }
  // The narrower circumflex stays on the j's dot axis even at Black.
  put('ĵ', paths(bodies.j, '.824 M266 30 L389 -79 L512 30'), 0, 2);
  put('ĥ', paths(g.h.d, '.765 M163 -139 L300 -202 L437 -139'), 0, 2);
  put('Ĺ', paths(g.L.d, move(lastPen('Á'), -113, 0)), 0, 2);
  put('ĺ', paths(g.l.d, move(lastPen('Á'), -56, 0)), 0, 2);
  // Å's attached ring bridges both U stems at Bold. Use the detached ring.
  put('Ů', paths(map(g.U.d, x => 300 + (x - 300) * 1.087, y => y), move(lastPen('å'), 0, -54)), 1, 2);
  put('ů', paths(g.u.d, lastPen('å')), 1, 2);

  // The Czech and Slovak side caron has its own space beside the ascender.
  // On ď a slimmer bowl makes room for it without borrowing the next cell.
  const side = '.814 M459 34 C459 101 446 152 409 204';
  put('Ľ', paths(g.L.d, move(side, -34, 19)), 0, 2);
  put('ľ', paths(g.l.d, move(side, 41, -56)), 0, 2);
  put('ď', paths(
    '.913 M337 23 L337 678',
    '.851 M321 316 C286 258 250 225 205 225 C122 225 95 302 95 437 L95 473 C95 607 122 685 205 685 C250 685 286 652 321 594',
    '.75 M517 -32 C517 40 510 78 504 127'), 1, 2);
  put('ť', paths(g.t.d.split('\n')[0], '.84 M85 232 L388 232',
    '.818 M493 -72 C493 -7 476 40 437 86'), 0, 2);
  put('Ŀ', paths(g.L.d, '1.19 M414 361'), 0, 2);
  put('ŀ', paths(g.l.d, '1.17 M491 365'), 0, 2);

  // Polish ogoneks are attached and sweep right. The comma below Romanian
  // S/T and Latvian letters is detached; a true cedilla curls back left.
  const hook = '.792 M449 694 C392 736 351 776 351 825 C351 887 410 910 486 885';
  put('Ą', paths(bodies.A, move(hook, 21, 0)), 1);
  // Continue the stem past the bowl before turning back. An attached
  // hook can pinch off a tiny second counter between the two curves.
  const sweep = x => `L${x} 724 C${x} 768 417 782 417 826 C417 880 460 915 514 894`;
  put('ą', g.a.d.replace(/^\.9 /, '.894 ').replace('L474 677', sweep(474)), 1);
  put('Ę', paths(g.E.d, hook));
  put('ę', paths(g.e.d, move(hook, -67, -1)), 1);
  put('Į', paths(g.I.d, move(hook, -98, 0)));
  put('į', paths(g.i.d, move(hook, -96, 0)), 0, 2);
  put('Ų', paths(g.U.d, move(hook, -92, 1)));
  put('ų', paths('.894 M477 232 ' + sweep(477), g.u.d.split('\n')[1]));
  const commaBelow = '.717 M342 836 C342 865 317 891 273 907';
  const below = [ ['ĢĶķĻļŅņŖŗȘșȚț', commaBelow], ['ŞşŢţ', lastPen('Ç')] ];
  for (const [letters, pen] of below) {
    for (const ch of letters) {
      const base = ch.normalize('NFD')[0];
      const dx = ({ ŗ: -65, ţ: 43, ț: 41, ļ: 43 })[ch] ?? 0;
      put(ch, paths(bodies[base] ?? g[base].d, move(pen, dx, 0)), g[base].check.holes, pen === commaBelow ? 2 : 1);
    }
  }
  // Latvian lowercase g takes a turned comma above the descender loop.
  put('ģ', paths(g.g.d, turn(commaBelow, 420)), 1, 2);

  // Cross-stems, historical letters and digraphs. No discretionary shaping
  // is necessary for the IJ code points; each fits into exactly one cell.
  put('Đ', g['Ð'].d, 1);
  put('đ', paths(
    '.93 M395 -88 L395 678',
    '.894 M377 327 C338 260 294 225 235 225 C144 225 97 302 97 438 L97 472 C97 608 144 685 235 685 C294 685 338 650 377 583',
    '.8 M234 74 L515 74'), 1);
  put('Ħ', paths('.924 M172 32 L172 678 M428 32 L428 678',
    '.83 M193 409 L407 409 M89 196 L511 196'), 1);
  put('ħ', paths('.919 M181 -87 L181 678',
    '.902 M496 678 L496 384 C496 280 462 225 380 225 C308 225 249 274 198 347',
    '.799 M92 80 L343 80'));
  put('Ŧ', paths(g.T.d, '.835 M147 359 L453 359'));
  put('ŧ', paths(g.t.d, '.802 M101 437 L417 437'));
  put('ĸ', paths('.938 M124 232 L124 678', ...g.k.d.split('\n').slice(1)));
  put('Ŋ', paths('.916 M120 678 L120 66 L150 66 L460 639',
    '.936 M480 66 L480 657 C480 817 423 885 303 885 L241 885'));
  put('ŋ', paths('.938 M123 232 L123 678',
    '.926 M141 347 C198 274 259 225 342 225 C438 225 480 280 480 384 L480 714 C480 832 426 884 321 884 L283 884'));
  put('Ĳ', paths('.919 M122 66 L122 678',
    '.901 M314 66 L473 66 L473 520 C473 636 421 685 304 685'), 0, 2);
  put('ĳ', paths('.917 M130 232 L130 678 M436 232 L436 708 C436 829 382 884 270 884 L227 884',
    '1.165 M130 -8 M436 -8'), 0, 4);
  put('ŉ', paths('.808 M150 -88 C150 -17 145 29 106 72',
    '.917 M174 249 L174 678', '.9 M493 678 L493 392 C493 287 453 225 370 225 C292 225 237 283 193 356'), 0, 2);
  put('ſ', paths(g.f.d.split('\n')[0], '.82 M126 256 L244 256'));
  put('ẞ', '.929 M117 678 L117 266 C117 136 180 66 311 66 L480 66 L480 92 L328 325 C444 354 498 423 498 520 C498 622 431 678 313 678 L291 678');

  // The Latin-1 notices use a slightly tall enclosure, like a printer's stamp.
  // Keep small counters open by lightening the inner letter rather than scaling
  // a full-size C or R into the stamp with the same pen.
  const stamp = '.621 M300 69 C146 69 80 148 80 372 C80 596 146 675 300 675 C454 675 520 596 520 372 C520 148 454 69 300 69 Z';
  put('©', paths(stamp,
    '.639 M374 269 C350 246 332 239 305 239 C239 239 213 291 213 372 C213 453 239 505 305 505 C332 505 350 498 374 475'), 1, 2);
  put('®', paths(stamp,
    '.611 M227 508 L227 237 L306 237 C359 237 386 264 386 313 C386 362 359 389 306 389 L242 389',
    '.61 M318 405 L388 507'), 2, 2);
  put('¤', paths('.843 M300 202 C196 202 132 267 132 372 C132 477 196 542 300 542 C404 542 468 477 468 372 C468 267 404 202 300 202 Z',
    '.798 M105 163 L158 222 M495 163 L442 222 M105 581 L158 522 M495 581 L442 522'), 1);
  const scroll = '.843 M438 86 C400 57 356 43 298 43 C202 43 143 84 143 150 C143 216 197 246 306 289 C416 332 475 371 475 445 C475 478 455 498 425 512';
  put('§', paths(scroll, turn(scroll, 372)), 1);
  put('¶', paths('.844 M325 678 L325 66 L490 66 L490 678',
    '.853 M307 66 L261 66 C158 66 101 121 101 224 C101 327 158 382 261 382 L307 382',
    'F M325 382 L261 382 C158 382 101 327 101 224 C101 121 158 66 261 66 L325 66 Z'));
  put('ª', paths('.793 M432 67 L432 397',
    '.782 M418 154 C387 96 343 60 287 60 C201 60 162 120 162 233 C162 346 201 404 287 404 C343 404 387 368 418 310',
    '.779 M157 581 L443 581'), 1, 2);
  put('º', paths('.796 M300 60 C206 60 155 115 155 232 C155 349 206 404 300 404 C394 404 445 349 445 232 C445 115 394 60 300 60 Z',
    '.779 M157 581 L443 581'), 1, 2);
  put('¨', lastPen('ä'), 0, 2);
  put('¯', lastPen('ā'));
  put('´', lastPen('á'));
  put('¸', lastPen('ç'));
  put('ˆ', lastPen('â'));
  put('ˇ', lastPen('č'));
  put('˘', breveLow);
  put('˙', dotLow);
  put('˚', lastPen('å'), 1);
  put('˛', move(hook, -119, 0));
  put('˜', lastPen('ã'));
  put('˝', doubleAcuteLow, 0, 2);

  // Superior and inferior figures share a 372-unit height. Fractions have
  // their own narrow forms; the dividing stroke clears both diagonally.
  const smallFigures = [
    ['.785 M300 35 C222 35 184 79 184 178 L184 266 C184 365 222 409 300 409 C378 409 416 365 416 266 L416 178 C416 79 378 35 300 35 Z', 1],
    ['.785 M198 129 L306 41 L329 41 L329 388 M195 403 L421 403'],
    ['.773 M183 99 C205 58 243 35 300 35 C367 35 410 71 410 133 C410 187 374 226 327 269 L186 389 L186 403 L420 403'],
    ['.765 M188 41 L398 41 L398 58 L285 183 L285 194 C368 194 420 231 420 301 C420 370 367 409 289 409 C245 409 204 396 176 368'],
    ['.77 M267 41 L169 282 L169 298 L452 298 M377 171 L377 403'],
    ['.775 M398 41 L207 41 L198 202 C229 187 256 183 294 183 C372 183 418 226 418 293 C418 365 368 409 291 409 C244 409 208 395 178 370'],
    ['.77 M387 60 C362 43 338 35 307 35 C224 35 180 89 180 206 L180 275 C180 364 219 409 300 409 C372 409 418 365 418 299 C418 234 377 192 307 192 C263 192 224 211 196 246', 1],
    ['.778 M183 41 L414 41 L414 61 L249 401'],
    ['.746 M300 35 C230 35 194 74 194 125 C194 172 233 197 300 216 C377 237 422 262 422 318 C422 376 376 409 300 409 C224 409 178 376 178 318 C178 262 223 237 300 216 C367 197 406 172 406 125 C406 74 370 35 300 35 Z', 2],
  ];
  smallFigures.push([turn(smallFigures[6][0], 222), 1]);
  for (const [index, [d, holes]] of smallFigures.entries()) {
    put('⁰¹²³⁴⁵⁶⁷⁸⁹'[index], d, holes);
    put('₀₁₂₃₄₅₆₇₈₉'[index], move(d, 0, 465), holes);
  }
  for (const [up, down, d, parts] of [
    ['⁺', '₊', '.756 M162 222 L438 222 M300 84 L300 360'],
    ['⁻', '₋', '.756 M162 222 L438 222'],
    ['⁼', '₌', '.75 M162 135 L438 135 M162 309 L438 309', 2],
    ['⁽', '₍', '.766 M367 25 C286 69 242 139 242 222 C242 305 286 375 367 419'],
    ['⁾', '₎', '.766 M233 25 C314 69 358 139 358 222 C358 305 314 375 233 419'],
  ]) {
    put(up, d, 0, parts);
    put(down, move(d, 0, 465), 0, parts);
  }
  const one = '.701 M95 108 L177 52 L190 52 L190 283';
  const three = '.64 M101 52 L229 52 L229 63 L167 141 C214 145 238 173 238 213 C238 261 201 285 156 285 C126 285 104 279 86 265';
  const two = '.664 M359 499 C376 468 396 455 429 455 C478 455 504 480 504 524 C504 558 481 588 441 625 L366 683 L366 695 L511 695';
  const four = '.627 M384 449 L324 610 L324 622 L516 622 M459 561 L459 702';
  const slash = '.659 M102 677 L498 67';
  put('¼', paths(one, slash, four), 0, 3);
  put('½', paths(one, slash, two), 0, 3);
  put('¾', paths(three, slash, four), 0, 3);
  put('⁄', slash);

  // Editorial marks. Keep the primes higher and more sharply inclined than
  // straight quotes, and centre the figure dash on the lining figures.
  put('‒', '.882 M104 372 L496 372');
  put('―', g['—'].d);
  put('‖', '.844 M176 -32 L176 858 M424 -32 L424 858', 0, 2);
  put('†', paths('.917 M300 41 L300 803', '.865 M117 256 L483 256'));
  put('‡', paths(g['†'].d, '.865 M117 588 L483 588'));
  put('‥', '1.178 M166 663 M434 663', 0, 2);
  put('‧', '1.016 M300 423');
  put('′', '.928 M370 4 L230 263');
  put('″', '.882 M228 4 L111 263 M489 4 L372 263', 0, 2);
  put('‵', mirror(g['′'].d));
  put('‶', mirror(g['″'].d), 0, 2);
  put('⁎', move(g['*'].d, 0, 138));
  put('⁑', '.765 M300 19 L300 311 M174 92 L426 238 M174 238 L426 92 M300 470 L300 762 M174 543 L426 689 M174 689 L426 543', 0, 2);
  put('™', paths('.686 M78 60 L214 60 M146 81 L146 350',
    '.587 M336 352 L336 60 L425 222 L514 60 L514 352'), 0, 2);
  put('ℓ', '.876 M112 552 C294 425 436 288 436 125 C436 55 400 17 342 17 C257 17 214 100 214 266 L214 522 C214 629 257 685 355 685 C414 685 454 661 488 617', 1);
  put('₹', paths('.84 M115 66 L488 66 M115 269 L468 269',
    '.84 M243 66 C349 66 381 157 381 243 C381 348 303 404 181 404 L139 404 L139 420 L438 672'));
  put('₽', paths('.931 M184 678 L184 66 L313 66 C435 66 497 124 497 211 C497 306 435 362 313 362 L92 362',
    '.812 M92 541 L412 541'), 1);

  // Relations and calculus. The comparisons and set operators use the same
  // 424 axis as +, while integral signs take the full bracket height.
  put('∀', flip(bodies.A, 372), 1);
  put('∃', mirror(g.E.d));
  put('∄', paths('.841 M112 66 L492 66 L492 678 L105 678', '.804 M471 359 L153 359',
    '.748 M159 783 L369 -39'), 2);
  put('∂', '.906 M148 62 C182 34 224 17 277 17 C431 17 495 152 495 388 C495 599 421 685 284 685 C170 685 103 610 103 501 C103 385 173 313 286 313 C359 313 421 343 472 404', 1);
  put('∇', flip(g['∆'].d, 372), 1);
  const element = paths('.858 M475 191 L334 191 C182 191 104 275 104 424 C104 573 182 657 334 657 L475 657',
    '.813 M125 424 L459 424');
  pair('∈∋', element);
  const cancel = '.747 M151 794 L449 54';
  put('∉', paths(element, cancel), 2);
  put('∌', paths(mirror(element), cancel), 2);
  const product = paths('.887 M93 66 L507 66', '.93 M176 87 L176 678 M424 87 L424 678');
  pair('∏∐', product, 0, 1, d => flip(d, 372));
  put('∓', flip(g['±'].d), 0, 2);
  pair('∕∖', '.859 M120 728 L480 120');
  put('∗', move(g['*'].d, 0, 96));
  put('∘', move(g['°'].d, 0, 234), 1);
  put('∙', '1.822 M300 424');
  put('⋅', '1.441 M300 424');
  put('∥', '.857 M178 53 L178 792 M422 53 L422 792', 0, 2);
  put('∣', '.857 M300 53 L300 792');
  put('∞', '.746 M300 424 C262 344 233 290 177 290 C118 290 86 342 86 424 C86 506 118 558 177 558 C233 558 262 504 300 424 C338 344 367 290 423 290 C482 290 514 342 514 424 C514 506 482 558 423 558 C367 558 338 504 300 424 Z', 2);
  put('∟', '.843 M108 234 L108 620 L492 620');
  put('∠', '.843 M435 234 L107 602 L107 620 L492 620');
  pair('∧∨', '.86 M105 636 L286 213 L314 213 L495 636', 0, 1, flip);
  pair('∩∪', '.875 M114 636 L114 429 C114 275 174 206 300 206 C426 206 486 275 486 429 L486 636', 0, 1, flip);
  const integral = '.909 M110 852 C231 852 276 801 284 659 L316 145 C324 3 369 -48 490 -48';
  put('∫', integral);
  put('∮', paths(integral,
    '.745 M300 218 C183 218 119 286 119 402 C119 518 183 586 300 586 C417 586 481 518 481 402 C481 286 417 218 300 218 Z'), 2);
  pair('∴∵', '1.19 M300 255 M125 593 M475 593', 0, 3, flip);
  put('∼', '.873 M104 496 C193 224 407 624 496 352');
  // Stacked operators need the shallower wave from ≈ to clear the bar below.
  const wave = g['≈'].d.split('\n')[0];
  put('≃', paths(move(wave, 0, 5), move(g['−'].d, 0, 119)), 0, 2);
  put('≅', paths(move(wave, 0, -115), move(g['='].d, 0, 134)), 0, 3);
  pair('≔≕', paths('1.07 M134 298 M134 550', '.838 M337 310 L501 310 M337 538 L501 538'), 0, 4);
  put('≡', '.828 M105 215 L495 215 M105 424 L495 424 M105 633 L495 633', 0, 3);
  put('≢', paths(g['≡'].d, '.796 M468 50 L132 798'));
  pair('≪≫', '.784 M269 202 L88 424 L269 646 M504 202 L323 424 L504 646', 0, 2);
  pair('≮≯', paths('.787 M479 164 L95 424 L479 684', '.737 M217 789 L461 59'), 1, 1, turn);
  const subset = '.867 M479 215 L324 215 C184 215 110 286 110 424 C110 562 184 633 324 633 L479 633';
  pair('⊂⊃', subset);
  pair('⊆⊇', paths(move(subset, 0, -105), '.819 M111 718 L479 718'), 0, 2);
  for (const ch of '⊄⊅') put(ch, paths(ch === '⊄' ? subset : mirror(subset), cancel), 1);
  const orbit = '.774 M300 212 C171 212 90 294 90 424 C90 554 171 636 300 636 C429 636 510 554 510 424 C510 294 429 212 300 212 Z';
  put('⊕', paths(orbit, '.747 M110 424 L490 424 M300 232 L300 616'), 4);
  put('⊖', paths(orbit, '.747 M110 424 L490 424'), 2);
  put('⊗', paths(orbit, '.747 M166 290 L434 558 M166 558 L434 290'), 4);
  put('⊙', paths(orbit, '1.138 M300 424'), 1, 2);
  pair('⊤⊥', paths('.848 M103 225 L497 225', '.874 M300 245 L300 623'), 0, 1, flip);
  pair('⊢⊣', paths('.874 M108 217 L108 631', '.848 M129 424 L492 424'));
  put('⋮', '1.137 M300 158 M300 424 M300 690', 0, 3);
  put('⋯', move(g['…'].d, 0, -248), 0, 3);
  pair('⋰⋱', '1.079 M108 666 M300 424 M492 182', 0, 3);
  pair('⌈⌉', '.887 M448 16 L188 16 L188 788');
  pair('⌊⌋', flip(g['⌈'].d, 402));
  pair('⟨⟩', '.897 M398 8 L168 388 L168 416 L398 796');

  // Greek identifiers to accompany λ, μ and π in formulae and source code.
  // Letter forms keep the text baseline rather than growing to display size.
  for (const [capital, latin] of Object.entries({ Α: 'A', Β: 'B', Ε: 'E', Μ: 'M', Τ: 'T' })) {
    put(capital, g[latin].d, g[latin].check.holes);
  }
  put('Γ', '.933 M144 678 L144 66 L495 66');
  put('Θ', paths(g.O.d, '.82 M125 372 L475 372'), 2);
  put('Δ', g['∆'].d, 1);
  put('Λ', flip(g.V.d, 372));
  put('Π', '.938 M122 678 L122 66 L478 66 L478 678');
  put('Σ', g['∑'].d);
  put('Ω', '.863 M103 678 L221 678 L221 650 C150 579 104 470 104 323 C104 150 174 59 300 59 C426 59 496 150 496 323 C496 470 450 579 379 650 L379 678 L497 678');
  put('α', '.911 M482 234 C425 400 408 685 265 685 C160 685 102 604 102 461 C102 315 159 225 265 225 C412 225 426 526 489 674', 1);
  put('β', '.895 M123 884 L123 217 C123 78 183 17 298 17 C405 17 463 74 463 163 C463 260 405 326 271 337 C432 342 499 395 499 512 C499 626 428 685 320 685 C254 685 194 662 141 604', 1);
  put('γ', '.906 M110 232 C241 232 265 488 314 677 M490 232 C401 408 300 671 300 884');
  put('δ', '.91 M427 41 C394 23 345 17 296 17 C214 17 166 44 166 98 C166 224 495 204 495 464 C495 608 433 685 299 685 C174 685 105 609 105 482 C105 364 170 284 317 252', 1);
  put('ε', '.883 M460 264 C424 237 375 225 306 225 C201 225 137 271 137 341 C137 411 193 445 295 445 L359 445 M270 445 C162 451 115 493 115 562 C115 645 180 685 299 685 C378 685 433 666 474 635');
  put('θ', paths('.913 M300 17 C174 17 112 129 112 351 C112 573 174 685 300 685 C426 685 488 573 488 351 C488 129 426 17 300 17 Z',
    '.804 M135 351 L465 351'), 2);
  put('σ', '.897 M504 232 L286 232 C166 232 102 311 102 458 C102 603 166 685 286 685 C406 685 470 603 470 458 C470 311 406 232 286 232', 1);
  put('τ', paths('.873 M97 232 L503 232',
    '.919 M276 253 L276 519 C276 639 318 685 420 685 L459 685'));
  put('ω', paths('.844 M150 232 C109 304 91 383 91 485 C91 619 128 685 193 685 C262 685 300 615 300 500 L300 419',
    '.844 M450 232 C491 304 509 383 509 485 C509 619 472 685 407 685 C338 685 300 615 300 500'));

  // Navigation and mapping. Keep the small arrowheads out of the shaft
  // endpoints; in ⇒ and ⇔ the two rails land just inside both diagonals.
  put('↔', paths('.791 M212 246 L94 424 L212 602 M388 246 L506 424 L388 602',
    '.752 M124 424 L476 424'));
  put('↕', paths('.843 M128 277 L300 110 L472 277 M128 571 L300 738 L472 571',
    '.793 M300 153 L300 695'));
  pair('↩↪', paths('.814 M263 373 L94 544 L263 715',
    '.796 M135 544 L318 544 C434 544 496 488 496 357 C496 226 434 170 318 170 L279 170'));
  pair('↰↱', paths('.828 M270 93 L98 260 L270 427', '.79 M143 260 L478 260 L478 693'));
  pair('↲↳', flip(g['↰'].d));
  put('↴', paths('.826 M131 475 L310 651 L489 475', '.804 M310 606 L310 181 L105 181'));
  pair('↦↤', paths('.823 M333 235 L504 424 L333 613 M99 235 L99 613', '.79 M119 424 L460 424'));
  pair('⇒⇐', paths('.826 M295 155 L504 424 L295 693',
    '.782 M94 328 L393 328 M94 520 L393 520'));
  pair('⇑⇓', paths('.814 M97 325 L300 111 L503 325',
    '.782 M205 246 L205 695 M395 246 L395 695'), 0, 1, flip);
  put('⇔', paths('.767 M215 161 L86 424 L215 687 M385 161 L514 424 L385 687',
    '.753 M154 337 L446 337 M154 511 L446 511'), 1);
  const twoWays = paths('.789 M380 111 L496 235 L380 359', '.763 M103 235 L460 235');
  pair('⇄⇆', paths(twoWays, turn(twoWays, 424)), 0, 2);
  pair('⇥⇤', paths('.787 M488 147 L488 701 M215 249 L334 424 L215 599',
    '.752 M91 424 L296 424'), 0, 2);

  // Expose alternatives separately: choosing a zero should never also change
  // a letter. Where a base is redrawn, carry its accents along as well.
  const sets = [];
  const set = (name, glyphs) => sets.push({ name, glyphs });
  const family = (letters, d, holes = 0) => {
    const base = g[letters[0]];
    return Object.fromEntries([...letters].map(ch => {
      const { check } = g[ch];
      const suffix = g[ch].d.slice(base.d.length);
      return [ch, glyph(d + suffix, holes + check.holes - base.check.holes, check.parts)];
    }));
  };

  // Figures. The slash cuts the counter but never protrudes like an Ø.
  // The unmarked zero has longer walls and a flatter crown than either O.
  const zero = g['0'].d.split('\n')[0];
  set('Slashed zero', { 0: glyph(paths(zero, '.793 M152 573 L448 171'), 2) });
  set('Plain zero', { 0: glyph('.932 M269 59 L331 59 C422 59 469 114 469 218 L469 526 C469 630 422 685 331 685 L269 685 C178 685 131 630 131 526 L131 218 C131 114 178 59 269 59 Z', 1) });
  set('Barred zero', { 0: glyph(paths(zero, '.804 M136 372 L464 372'), 2) });
  set('One without a foot', { 1: glyph('.947 M140 234 L324 66 L358 66 L358 678') });
  set('Crossed seven', { 7: glyph(paths(g['7'].d, '.811 M189 390 L489 390')) });
  set('Closed four', { 4: glyph('.886 M404 677 L404 66 L369 66 L96 461 L96 485 L505 485', 1) });

  const aBowl = '.915 M458 331 C408 264 343 225 274 225 C159 225 104 298 104 434 L104 476 C104 612 159 685 274 685 C343 685 408 646 458 579';
  const singleA = paths('.932 M475 233 L475 677', aBowl);
  set('Single-storey a', {
    ...family('aàáâãäåāă', singleA, 1),
    ą: glyph(paths('.894 M475 233 ' + sweep(475), aBowl), 1),
  });

  // The upper eye of the binocular g sits left of centre to leave a clear
  // ear. The link becomes the left side of the lower loop, without a knot.
  const doubleG = paths(
    '.799 M265 218 C162 218 111 271 111 358 C111 445 162 498 265 498 C368 498 419 445 419 358 C419 271 368 218 265 218 Z',
    '.774 M393 246 C419 219 452 209 500 209',
    '.79 M195 504 C123 550 126 649 255 649 L361 649 C460 649 503 684 503 756 C503 834 433 887 282 887 C144 887 92 853 92 780 C92 723 127 672 181 644');
  set('Double-storey g', family('gĝğġģ', doubleG, 2));

  const stemI = '.945 M167 232 L331 232 L331 678';
  const plainI = { i: glyph(paths(stemI, '1.235 M331 -8'), 0, 2), ı: glyph(stemI) };
  for (const ch of 'ìíîïĩīĭ') {
    plainI[ch] = glyph(paths(stemI, move(lastPen(ch), 16, 0)), 0, g[ch].check.parts);
  }
  plainI.į = glyph(paths(plainI.i.d, move(hook, -120, 0)), 0, 2);
  set('Unfooted i', plainI);

  const upright = '.948 M159 23 L348 23 L348 677';
  set('Straight l', {
    l: glyph(upright),
    ł: glyph(paths(upright, '.826 M147 453 L477 249')),
    ĺ: glyph(paths(upright, move(lastPen('Á'), 12, 0)), 0, 2),
    ļ: glyph(paths(upright, move(commaBelow, 30, 0)), 0, 2),
    ľ: glyph(paths('.94 M122 23 L296 23 L296 677', move(side, 58, -54)), 0, 2),
    ŀ: glyph(paths('.94 M122 23 L282 23 L282 677', '1.112 M493 388'), 0, 2),
  });
  const leggedR = paths('.923 M115 232 L219 232 L219 467 L219 657',
    '.923 M219 467 C219 302 366 211 488 232', '.855 M114 678 L437 678');
  set('Footed r', family('rŕŗř', leggedR));
  set('Straight-tailed Q', { Q: glyph(paths(g.O.d, '.876 M310 506 L490 751'), 1) });
  const crossZ = family('ZŹŻŽ', paths(g.Z.d, '.798 M138 380 L462 380'));
  const crossSmallZ = family('zźżž', paths(g.z.d, '.752 M161 455 L439 455'));
  set('Crossed Z and z', { ...crossZ, ...crossSmallZ });

  // Punctuation. A broken pipe has a shorter break than U+00A6. The quote
  // pen leans away from the grave. The five-spoke star sits on the plus axis.
  set('Broken pipe', { '|': glyph('.926 M300 -32 L300 304 M300 523 L300 858', 0, 2) });
  const quote = '1.019 M331 49 L257 238';
  set('Slanted quotes', {
    "'": glyph(quote),
    '"': glyph(paths(move(quote, -134, 0), move(quote, 134, 0)), 0, 2),
  });
  set('Five-spoke asterisk', {
    '*': glyph('.839 M300 213 L300 424 L495 360 M105 360 L300 424 L179 592 M317 448 L421 592'),
  });
  set('Raised colon and semicolon', {
    ':': glyph('1.262 M300 263 M300 585', 0, 2),
    ';': glyph(paths('1.262 M322 263', '1.147 M351 562 C351 648 321 712 250 761'), 0, 2),
  });
  const brace = '.855 M449 16 L309 16 L309 295 L146 402 L309 509 L309 788 L449 788';
  set('Angular braces', { '{': glyph(brace), '}': glyph(mirror(brace)) });
  set('High underscore', { _: glyph('.884 M88 712 L512 712') });
  set('Continuous dollar', {
    '$': glyph(paths(g.$.d.split('\n')[0], '.725 M300 -15 L300 764'), 2),
  });
  return sets;
}
