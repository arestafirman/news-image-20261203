// news-image-20261203 — program/v1 entry point.
// Copies the pre-rendered poster (entry.png) into MAKEFUN_OUTPUT_DIR.
// Node 22 stdlib only, no network, fully deterministic.
import { copyFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";

mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
