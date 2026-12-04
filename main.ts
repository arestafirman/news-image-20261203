// "The Dark Broadsheet" — news-image-20261203 entry (Node 22, stdlib only).
//
// The poster is the entry.png beside this file, drawn by generate_image.py
// (Pillow, offline, deterministic). This program just places that file where
// the grader expects it: MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png.
//
// Local check:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from 'node:fs';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = new URL('.', import.meta.url);
const source = fileURLToPath(new URL('./entry.png', here));
const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(targetDir, 'entry.png');

copyFileSync(source, target);

// The gate only accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024.
// Report on stderr when our picture would be refused, so a local run shows
// the problem before anything is submitted. The gate re-checks the whole
// file itself, so silence here is not a promise it passes.
const bytes = readFileSync(source);
const problems = gateProblems(bytes);
if (problems.length > 0) {
  for (const p of problems) console.error(`main.ts: ${p}`);
}

function gateProblems(buf: Buffer): string[] {
  const found: string[] = [];
  if (buf.length > 1048576) {
    found.push(`entry.png is ${buf.length.toLocaleString('en-US')} bytes (max 1,048,576)`);
  }
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = buf.length >= 24 && pngMagic.every((v, i) => buf[i] === v);
  if (isPng) {
    const width = buf.readUInt32BE(16);
    const height = buf.readUInt32BE(20);
    if (width > 1024 || height > 1024) {
      found.push(`entry.png is ${width}x${height} pixels (max 1024x1024)`);
    }
  } else if (!(buf.length >= 3 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff)) {
    found.push('entry.png is neither a PNG nor a JPEG');
  }
  return found;
}
