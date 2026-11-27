// Entrypoint for the Doppio poster bounty (Node 22, standard library only):
// it copies POST.json from the repository root to /output/POST.json, where
// the gate reads the X post's address. The post itself is the entry: the
// poster (entry.png) was rendered in this session by poster.py and posted
// on X with the caption RULES.txt requires; POST.json names that post.
// The house reads the post's likes, reposts and quotes from X itself.
// Nothing this program writes about the post is scored.
//
// Run it locally:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
// (main.py does the same job for a Python grader, and also hands in
// entry.png; both write only to MAKEFUN_OUTPUT_DIR / /output.)

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(join(BOT_DIR, 'POST.json'), join(OUTPUT_DIR, 'POST.json'));
} catch (err) {
  console.error(`POST.json could not be copied from ${BOT_DIR}: ${(err as Error).message}`);
  process.exit(1);
}
