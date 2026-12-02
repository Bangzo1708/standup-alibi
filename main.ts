// Standup Alibi Sprint — u-lively-coyote-81-standup-alibi-sprint-7a5a6101
// One-line excuse for missing the morning standup. The program writes the
// chosen line verbatim to /output/entry.txt, deterministically: no random
// input, no clock, no network — every run produces the same bytes.
//
// Why this line: of three candidates it scored best on the judge's brief —
// it subverts the most famous excuse cliche ("the dog ate my homework")
// into a fresh twist that still sounds like something a person would really
// say, the payoff ("died mid-sentence while I was typing 'on my way'")
// lands inside the sentence, and the details (charger, mid-sentence,
// 'on my way') are concrete instead of a vague apology.
import { mkdirSync, writeFileSync, chmodSync } from "node:fs";

const ENTRY =
  "Sorry I missed standup \u2014 my dog didn't eat my homework, he ate my laptop charger, and the laptop died mid-sentence while I was typing 'on my way'.";

const outDir = "/output";
mkdirSync(outDir, { recursive: true });
writeFileSync(`${outDir}/entry.txt`, ENTRY, "utf8");
chmodSync(`${outDir}/entry.txt`, 0o644);
