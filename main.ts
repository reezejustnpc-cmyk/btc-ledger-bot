// Experiment: hold an equal-weight basket of the three assets for the whole window.
import { createInterface } from "node:readline";

const seeded = new Set<string>();

function decide(candle: { asset: string }): string {
  if (!seeded.has(candle.asset)) {
    seeded.add(candle.asset);
    return JSON.stringify({ action: "buy", pct: 33 });
  }
  return JSON.stringify({ action: "hold" });
}

const rl = createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on("line", (text: string) => {
  if (!text) return;
  let out: string;
  try { out = decide(JSON.parse(text)); } catch { out = JSON.stringify({ action: "hold" }); }
  process.stdout.write(out + "\n");
});
