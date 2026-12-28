#!/usr/bin/env node
/**
 * contact_sheet.mjs — Assemble or capture a fail-loudly multi-regime UI contact sheet.
 *
 * Two modes (mixable per scenario):
 *   1. Assemble existing PNGs from your project's own Playwright/browser harness (no browser needed for HTML):
 *      node contact_sheet.mjs manifest.json --out sheet.html [--png sheet.png]
 *   2. Capture standalone HTML/URL probes via Playwright (fresh context per scenario, fails loudly on HTTP/hook/payload errors):
 *      node contact_sheet.mjs manifest.json --target page.html --out sheet.html [--png sheet.png]
 *
 * manifest.json:
 *   {
 *     "title": "Feature Review",
 *     "hook": "renderApp",            // optional window.<hook>(payload, noop) for live capture
 *     "scenarios": [
 *       {
 *         "axis": "asymmetry",
 *         "label": "50 items + 1 high-risk delete",
 *         "expected": "High-risk pinned, safe batch approve available",
 *         "actual": "58 buttons, 49 manual clicks required",
 *         "verdict": "fail",          // optional: "pass" | "warn" | "fail"
 *         "image": "shots/storm.png", // Mode 1: existing PNG path (relative to manifest or absolute)
 *         "url": "http://...",        // Mode 2: per-scenario URL/file (or use --target)
 *         "payload": [...],           // Mode 2: requires hook (fails if unused)
 *         "waitFor": "#ready"         // Mode 2: optional selector to await before capture
 *       }
 *     ]
 *   }
 */

import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, isAbsolute, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const KNOWN_FLAGS = new Set(["--out", "--png", "--title", "--target", "--viewport"]);

function parseArgs(argv) {
  const pos = [];
  const opts = { out: "contact-sheet.html", png: "", title: "", target: "", viewport: "1440x900" };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith("--")) {
      if (!KNOWN_FLAGS.has(a)) throw new Error(`Unknown flag: ${a}`);
      if (i + 1 >= argv.length) throw new Error(`Missing value for ${a}`);
      opts[a.slice(2)] = argv[++i];
    } else {
      pos.push(a);
    }
  }
  if (!pos[0]) throw new Error("Usage: node contact_sheet.mjs <manifest.json> [--target <page.html|url>] --out <sheet.html> [--png <sheet.png>]");
  return { manifestPath: resolve(pos[0]), opts };
}

async function launchChromium() {
  const require = createRequire(import.meta.url);
  const candidates = [];
  if (process.env.PLAYWRIGHT_PATH) candidates.push(process.env.PLAYWRIGHT_PATH);
  let cur = resolve(process.cwd());
  for (let i = 0; i < 6; i++) {
    candidates.push(join(cur, "node_modules", "playwright"), join(cur, "node_modules", "playwright-core"));
    const parent = dirname(cur);
    if (parent === cur) break;
    cur = parent;
  }
  candidates.push("playwright");
  for (const cand of new Set(candidates)) {
    try {
      if (cand !== "playwright" && !existsSync(cand)) continue;
      const mod = require(cand);
      if (mod?.chromium) return mod.chromium.launch({ headless: true });
    } catch {}
  }
  throw new Error("Playwright not found. Install it (`npm i -D playwright`) or set PLAYWRIGHT_PATH.");
}

const esc = (s) =>
  String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

function toUrl(raw, baseDir) {
  if (/^https?:\/\//i.test(raw)) return raw;
  const p = isAbsolute(raw) ? raw : resolve(baseDir, raw);
  if (!existsSync(p)) throw new Error(`Target file not found: ${p}`);
  return pathToFileURL(p).href;
}

async function captureLive(browser, sc, url, hook, viewport) {
  if (sc.payload !== undefined && !hook) {
    throw new Error(`Scenario "${sc.label || sc.id}" provides "payload" without a "hook" — refusing silent no-op.`);
  }
  const ctx = await browser.newContext({ viewport, deviceScaleFactor: 1 });
  const errors = [];
  try {
    const page = await ctx.newPage();
    await page.addInitScript(() => { window.__xss = 0; });
    page.on("pageerror", (e) => errors.push(`pageerror: ${e.message}`));
    page.on("console", (m) => { if (m.type() === "error") errors.push(`console.error: ${m.text()}`); });
    page.on("requestfailed", (req) => errors.push(`requestfailed: ${req.url()}`));

    const resp = await page.goto(url, { waitUntil: "domcontentloaded", timeout: 15000 });
    if (resp && resp.status() >= 400) {
      errors.push(`HTTP ${resp.status()} on ${resp.url()}`);
    }
    if (sc.waitFor) {
      await page.waitForSelector(sc.waitFor, { timeout: 10000 });
    } else {
      await page.waitForTimeout(80);
    }
    if (hook && sc.payload !== undefined) {
      await page.evaluate(({ h, p }) => {
        if (typeof window[h] !== "function") throw new Error(`window.${h} is not a function`);
        window[h](p, () => {});
      }, { h: hook, p: sc.payload });
      await page.waitForTimeout(100);
    }
    if (sc.setupJs) {
      await page.evaluate(sc.setupJs);
      await page.waitForTimeout(80);
    }

    const health = await page.evaluate(() => {
      const isVis = (el) => {
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        return r.width > 0 && r.height > 0 && cs.display !== "none" && cs.visibility !== "hidden";
      };
      const overflowPx = Math.max(0, Math.max(document.documentElement.scrollWidth, document.body?.scrollWidth || 0) - window.innerWidth);
      const scrollHeight = Math.max(document.documentElement.scrollHeight, document.body?.scrollHeight || 0);
      const brokenTokens = /\b(undefined|NaN)\b|\[object Object\]/.test(document.body?.innerText || "");
      const dialogs = [...document.querySelectorAll('[role="dialog"], [role="alertdialog"], [aria-modal="true"], dialog[open]')].filter(isVis).length;
      const buttons = [...document.querySelectorAll("button, [role='button']")].filter(isVis).length;
      return { overflowPx, scrollHeight, viewportH: window.innerHeight, brokenTokens, dialogs, xssTriggered: window.__xss === 1, buttons };
    });

    if (health.xssTriggered) errors.push("XSS executed (window.__xss === 1)");
    const buf = await page.screenshot({ type: "png" });
    return { pngB64: buf.toString("base64"), errors, health };
  } finally {
    await ctx.close();
  }
}

function renderHtml(title, meta, panels) {
  const pill = (cls, txt) => `<span class="pill ${cls}">${esc(txt)}</span>`;
  const cards = panels
    .map((p) => {
      const pills = [];
      if (p.verdict) {
        const vc = p.verdict === "pass" ? "ok" : p.verdict === "fail" ? "bad" : "warn";
        pills.push(pill(vc, p.verdict.toUpperCase()));
      }
      if (p.health) {
        pills.push(p.errors.length === 0 ? pill("ok", "0 err") : pill("bad", `${p.errors.length} err`));
        pills.push(p.health.overflowPx <= 2 ? pill("ok", "0px overflow") : pill("bad", `${p.health.overflowPx}px overflow`));
        if (p.health.dialogs > 1) pills.push(pill("bad", `${p.health.dialogs} dialogs`));
        if (p.health.brokenTokens) pills.push(pill("bad", "NaN/undefined"));
        if (p.health.xssTriggered) pills.push(pill("bad", "XSS fired"));
        if (p.health.scrollHeight > p.health.viewportH * 1.5) {
          pills.push(pill("warn", `${p.health.scrollHeight}px tall (below fold)`));
        }
        pills.push(pill("neutral", `${p.health.buttons} buttons`));
      }
      const rows = [
        p.expected ? `<p class="kv"><b>Expected:</b> ${esc(p.expected)}</p>` : "",
        p.actual ? `<p class="kv"><b>Actual:</b> ${esc(p.actual)}</p>` : "",
        p.note ? `<p class="note">${esc(p.note)}</p>` : "",
        p.errors.length ? `<p class="err">${esc(p.errors[0].slice(0, 160))}</p>` : "",
      ].join("");
      return `<article class="panel">
  <header class="head">
    <div><span class="axis">${esc(p.axis)}</span><h2>${esc(p.label)}</h2>${rows}</div>
    <div class="pills">${pills.join("")}</div>
  </header>
  <div class="frame"><img src="data:image/png;base64,${p.pngB64}" alt="${esc(p.label)}" /></div>
</article>`;
    })
    .join("\n");

  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8" /><title>${esc(title)}</title><style>
*{box-sizing:border-box}
body{margin:0;padding:28px 32px 40px;background:#0b1020;color:#e5e7eb;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
.top{display:flex;justify-content:space-between;align-items:baseline;gap:16px;margin-bottom:22px;border-bottom:1px solid #1f2937;padding-bottom:14px}
.top h1{margin:0;font-size:22px;font-weight:650;color:#f8fafc}
.meta{font-size:13px;color:#94a3b8}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.panel{background:#111827;border:1px solid #1f2937;border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.head{padding:12px 14px;border-bottom:1px solid #1f2937;display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap}
.axis{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#93c5fd;background:rgba(59,130,246,.14);border:1px solid rgba(59,130,246,.3);border-radius:999px;padding:2px 8px;margin-bottom:5px}
.head h2{margin:0;font-size:15px;font-weight:600;color:#f8fafc}
.kv,.note{margin:4px 0 0;font-size:12px;color:#cbd5e1}
.note{color:#94a3b8}
.err{margin:4px 0 0;font-size:12px;color:#fca5a5;font-family:ui-monospace,monospace}
.pills{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.pill{font-size:11px;font-weight:600;padding:2px 8px;border-radius:999px;white-space:nowrap}
.pill.ok{background:rgba(16,185,129,.14);color:#6ee7b7;border:1px solid rgba(16,185,129,.3)}
.pill.warn{background:rgba(245,158,11,.16);color:#fcd34d;border:1px solid rgba(245,158,11,.35)}
.pill.bad{background:rgba(239,68,68,.18);color:#fca5a5;border:1px solid rgba(239,68,68,.45)}
.pill.neutral{background:rgba(148,163,184,.12);color:#cbd5e1;border:1px solid rgba(148,163,184,.22)}
.frame{background:#0f172a;padding:10px}
.frame img{display:block;width:100%;height:auto;border-radius:6px;border:1px solid #334155}
</style></head><body>
<div class="top"><h1>${esc(title)}</h1><div class="meta">${esc(meta)}</div></div>
<section class="grid">${cards}</section>
</body></html>`;
}

async function main() {
  const { manifestPath, opts } = parseArgs(process.argv.slice(2));
  const baseDir = dirname(manifestPath);
  const spec = JSON.parse(readFileSync(manifestPath, "utf8"));
  const scenarios = Array.isArray(spec) ? spec : spec.scenarios || [];
  if (!scenarios.length) throw new Error("Manifest has no scenarios.");

  const defaultHook = Array.isArray(spec) ? "" : spec.hook || "";
  const defaultTarget = opts.target || (!Array.isArray(spec) && spec.target) || "";
  const title = opts.title || (!Array.isArray(spec) && spec.title) || "Example-Driven Contact Sheet";
  const [vw, vh] = opts.viewport.split("x").map((n) => parseInt(n, 10));
  const viewport = { width: vw || 1440, height: vh || 900 };

  const needsBrowser = Boolean(opts.png) || scenarios.some((sc) => !sc.image);
  const browser = needsBrowser ? await launchChromium() : null;
  const panels = [];
  let hadFailures = false;

  try {
    for (const sc of scenarios) {
      const label = sc.label || sc.id || "scenario";
      if (sc.image) {
        const imgPath = isAbsolute(sc.image) ? sc.image : resolve(baseDir, sc.image);
        if (!existsSync(imgPath)) throw new Error(`Image not found for "${label}": ${imgPath}`);
        panels.push({
          id: sc.id || label,
          axis: sc.axis || "scenario",
          label,
          expected: sc.expected || "",
          actual: sc.actual || "",
          verdict: sc.verdict || "",
          note: sc.note || "",
          errors: [],
          health: null,
          pngB64: readFileSync(imgPath).toString("base64"),
        });
      } else {
        const rawTarget = sc.url || defaultTarget;
        if (!rawTarget) throw new Error(`Scenario "${label}" has neither "image" nor "url"/--target.`);
        const url = toUrl(rawTarget, sc.url ? baseDir : process.cwd());
        const res = await captureLive(browser, sc, url, sc.hook || defaultHook, viewport);
        if (res.errors.length > 0) hadFailures = true;
        panels.push({
          id: sc.id || label,
          axis: sc.axis || "scenario",
          label,
          expected: sc.expected || "",
          actual: sc.actual || "",
          verdict: sc.verdict || "",
          note: sc.note || "",
          errors: res.errors,
          health: res.health,
          pngB64: res.pngB64,
        });
      }
    }

    const outPath = resolve(opts.out);
    mkdirSync(dirname(outPath), { recursive: true });
    writeFileSync(outPath, renderHtml(title, `${panels.length} executed scenarios`, panels), "utf8");

    if (opts.png) {
      const pngPath = resolve(opts.png);
      mkdirSync(dirname(pngPath), { recursive: true });
      const sctx = await browser.newContext({ viewport: { width: 1560, height: 1000 }, deviceScaleFactor: 1 });
      const spage = await sctx.newPage();
      await spage.goto(pathToFileURL(outPath).href, { waitUntil: "load" });
      await spage.waitForTimeout(100);
      await spage.screenshot({ path: pngPath, fullPage: true });
      await sctx.close();
    }

    console.log(JSON.stringify({
      out: outPath,
      png: opts.png ? resolve(opts.png) : null,
      failed: hadFailures,
      panels: panels.map(({ id, axis, label, verdict, errors, health }) => ({ id, axis, label, verdict: verdict || null, errors, ...health })),
    }, null, 2));
    if (hadFailures) process.exitCode = 1;
  } finally {
    if (browser) await browser.close();
  }
}

main().catch((err) => {
  console.error(err?.message || String(err));
  process.exit(1);
});
