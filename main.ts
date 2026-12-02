import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";

const botDir = process.env.MAKEFUN_BOT_DIR ?? "/bot";
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

const source = resolve(botDir, "POST.json");
const target = resolve(outputDir, "POST.json");

try {
  const raw = readFileSync(source, "utf8");
  const parsed = JSON.parse(raw);
  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    throw new Error("POST.json must hold a JSON object");
  }
  if (typeof parsed.url !== "string" || parsed.url.length === 0) {
    throw new Error("POST.json must hold a url string");
  }
  mkdirSync(outputDir, { recursive: true });
  copyFileSync(source, target);
} catch (err) {
  process.stderr.write(`main.ts: ${err instanceof Error ? err.message : String(err)}\n`);
  process.exit(1);
}
