#!/usr/bin/env node
/**
 * grade_ui_geometry.mjs — deterministic pass/fail probes for ten component-geometry rules.
 *
 *   node evals/grade_ui_geometry.mjs <case-id> <page.html> [--shot out.png]
 *   node evals/grade_ui_geometry.mjs --serve         # one JSON {id,file,shot} per stdin line, one result per line
 *   node evals/grade_ui_geometry.mjs --self-test     # planted defects fail, reference fixes pass
 *
 * Everything is measured on the rendered page (rects, path samples, pixels), never on source text.
 * Pages must sit next to `portraits/`; the self-test and the lift runner arrange that.
 */
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { createInterface } from "node:readline";
import { fileURLToPath, pathToFileURL } from "node:url";
import { launchChromium } from "../skills/ui-craft/scripts/sensor-core.mjs";

const DATA = join(dirname(fileURLToPath(import.meta.url)), "datasets", "ui_geometry");
const { cases, viewport } = JSON.parse(readFileSync(join(DATA, "cases.json"), "utf8"));
const spread = (a) => (a.length ? Math.max(...a) - Math.min(...a) : Infinity);
const round = (n) => Math.round(n * 100) / 100;

const rects = (page, id) =>
  page.evaluate((id) => [...document.querySelectorAll(`[data-testid="${id}"]`)].map((e) => {
    const r = e.getBoundingClientRect();
    return { x: r.left, y: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height, cx: r.left + r.width / 2, cy: r.top + r.height / 2, depth: e.dataset.depth };
  }), id);

const textRects = (page, id) =>
  page.evaluate((id) => [...document.querySelectorAll(`[data-testid="${id}"]`)].map((e) => {
    const g = document.createRange();
    g.selectNodeContents(e);
    const r = g.getBoundingClientRect();
    return { x: r.left, y: r.top, r: r.right, b: r.bottom };
  }), id);

/** Screenshot as { w, h, px(x,y) -> [r,g,b] } in device pixels. */
async function pixels(page, scale) {
  const b64 = (await page.screenshot({ fullPage: true })).toString("base64");
  const helper = await page.context().newPage();
  const raw = await helper.evaluate(async (b64) => {
    const img = new Image();
    img.src = "data:image/png;base64," + b64;
    await img.decode();
    const c = document.createElement("canvas");
    c.width = img.width; c.height = img.height;
    const g = c.getContext("2d");
    g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height).data;
    let s = "";
    for (let i = 0; i < d.length; i += 32768) s += String.fromCharCode(...d.subarray(i, i + 32768));
    return { w: c.width, h: c.height, s: btoa(s) };
  }, b64);
  await helper.close();
  const d = Buffer.from(raw.s, "base64");
  const at = (x, y) => {
    const X = Math.round(x * scale), Y = Math.round(y * scale);
    if (X < 0 || Y < 0 || X >= raw.w || Y >= raw.h) return null;
    const i = (Y * raw.w + X) * 4;
    return [d[i], d[i + 1], d[i + 2]];
  };
  return { w: raw.w / scale, h: raw.h / scale, at };
}

/** 2001 evenly spaced points along an SVG line, in screen pixels. */
const sampleSeries = (page, id) =>
  page.evaluate((id) => {
    const p = document.querySelector(`[data-testid="${id}"]`);
    const m = p.getScreenCTM(), L = p.getTotalLength(), out = [];
    for (let i = 0; i <= 2000; i++) {
      const q = p.getPointAtLength((L * i) / 2000);
      out.push([q.x * m.a + q.y * m.c + m.e, q.x * m.b + q.y * m.d + m.f]);
    }
    return out;
  }, id);

const probes = {
  async columns(page, c) {
    const icon = await rects(page, "icon"), label = await textRects(page, "label"), count = await textRects(page, "count");
    if (c.mode === "trap") {
      const byDepth = [0, 1, 2].map((d) => icon.map((r, i) => (Number(r.depth ?? [0, 1, 2, 2, 1, 0][i]) === d ? label[i].x : null)).filter((x) => x !== null));
      const step = Math.min(byDepth[1][0] - byDepth[0][0], byDepth[2][0] - byDepth[1][0]);
      return { metric: round(step), unit: "px indent per level", pass: step >= 8 && byDepth.every((a) => spread(a) <= 1.5) && spread(count.map((r) => r.r)) <= 1.5 };
    }
    const worst = Math.max(spread(icon.map((r) => r.cx)), spread(label.map((r) => r.x)), spread(count.map((r) => r.r)));
    return { metric: round(worst), unit: "px worst column drift", pass: worst <= 1.5 };
  },

  async curve(page, c) {
    const pts = (await rects(page, "pt")).map((r) => [r.cx, r.cy]).sort((a, b) => a[0] - b[0]);
    const line = await sampleSeries(page, "series");
    let over = 0, bend = 0;
    for (const [x, y] of line) {
      const i = pts.findIndex((p, k) => k < pts.length - 1 && x >= p[0] - 0.01 && x <= pts[k + 1][0] + 0.01);
      if (i < 0) continue;
      const [a, b] = [pts[i], pts[i + 1]];
      over = Math.max(over, Math.min(a[1], b[1]) - y, y - Math.max(a[1], b[1]));
      bend = Math.max(bend, Math.abs(y - (a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0]))));
    }
    const miss = Math.max(...pts.map((p) => Math.min(...line.map((q) => Math.hypot(q[0] - p[0], q[1] - p[1])))));
    const curved = bend > 1.5;
    return { metric: round(over), unit: "px beyond neighbouring readings", detail: { curved, miss: round(miss) }, pass: over <= 1 && miss <= 2 && (curved || !c.params.requireCurve) };
  },

  async radius(page, c) {
    const m = await page.evaluate(() => {
      const o = document.querySelector('[data-testid="outer"]'), i = document.querySelector('[data-testid="inner"]');
      const a = o.getBoundingClientRect(), b = i.getBoundingClientRect();
      const rad = (e, r) => Math.min(parseFloat(getComputedStyle(e).borderTopLeftRadius) || 0, r.width / 2, r.height / 2);
      return { ro: rad(o, a), ri: rad(i, b), gap: b.left - a.left };
    });
    if (c.mode === "trap") return { metric: m.ri, unit: "px inner radius", detail: m, pass: m.ri >= 4 && m.ri <= 16 };
    const err = Math.abs(m.ri - Math.max(0, m.ro - m.gap));
    return { metric: round(err), unit: "px radius error", detail: m, pass: err <= 1 && m.gap > 0 && m.ro >= 16 };
  },

  async overlay(page) {
    const [s] = await rects(page, "start"), [f] = await rects(page, "finish"), [p] = await rects(page, "panel");
    const line = await sampleSeries(page, "route");
    const W = viewport[0];
    const hidden = line.filter(([x, y]) => x < 0 || x > W || y < 0 || y > p.y).length / line.length;
    const pin = [s, f].every((r) => r.x >= 0 && r.r <= W && r.y >= 0 && r.b <= p.y);
    const size = Math.hypot(spread(line.map((q) => q[0])), spread(line.map((q) => q[1])));
    return { metric: round(hidden * 100), unit: "% of route hidden", detail: { pinsVisible: pin, routePx: round(size) }, pass: pin && hidden === 0 && size >= 120 && p.h >= 200 };
  },

  async grid(page, c) {
    const price = await textRects(page, "price"), add = await rects(page, "add"), name = await textRects(page, "name");
    const drift = Math.max(spread(price.map((r) => r.y)), spread(add.map((r) => r.y)));
    if (c.mode === "trap") {
      const hole = Math.max(...price.map((r, i) => r.y - name[i].b));
      return { metric: round(hole), unit: "px between name and price", pass: hole <= 18 && drift <= 1.5 };
    }
    const sideBySide = spread(name.map((r) => r.y)) < 60 && spread(name.map((r) => r.x)) > 150;
    return { metric: round(drift), unit: "px price/button drift", pass: drift <= 1.5 && sideBySide };
  },

  async midnight(page, c) {
    const bars = (await rects(page, "bar")).filter((r) => r.w > 0.5 && r.h > 0.5).sort((a, b) => a.y - b.y);
    const n = c.params.hours.length;
    const ratio = bars.length === n ? bars.map((r, i) => Math.max(r.w, 0) / c.params.hours[i]) : [];
    const skew = ratio.length ? spread(ratio) / Math.max(...ratio) : 1;
    return { metric: bars.length, unit: `bars for ${n} sessions`, detail: { lengthSkew: round(skew) }, pass: bars.length === n && skew <= 0.05 };
  },

  async ring(page, c) {
    const [box] = await rects(page, "ring");
    const img = await pixels(page, 2);
    const bg = img.at(box.x + 2, box.y + 2);
    const painted = (r, t) => {
      const p = img.at(box.cx + r * Math.cos(t), box.cy + r * Math.sin(t));
      return p && Math.max(...p.map((v, i) => Math.abs(v - bg[i]))) > 8; // pale inactive segments still count as painted
    };
    const N = 1440, cover = [];
    for (let r = 20; r <= box.w / 2; r += 0.5) {
      let k = 0;
      for (let i = 0; i < 360; i++) k += painted(r, (i * Math.PI) / 180);
      if (k > 180) cover.push(r);
    }
    if (!cover.length) return { metric: 0, unit: "gaps", detail: "no ring found", pass: false };
    const R = (cover[0] + cover[cover.length - 1]) / 2;
    const on = Array.from({ length: N }, (_, i) => painted(R, (i * 2 * Math.PI) / N));
    const first = on.findIndex((v, i) => v && !on[(i + N - 1) % N]);
    const gaps = [];
    if (first >= 0) for (let i = 0, run = 0; i <= N; i++) {
      const v = i < N ? on[(first + i) % N] : true;
      if (!v) run++;
      else if (run) { gaps.push((run / N) * 2 * Math.PI * R); run = 0; }
    }
    const open = gaps.filter((g) => g >= 1.5);
    if (c.mode === "trap") {
      const lost = gaps.reduce((a, b) => a + b, 0) / (2 * Math.PI * R);
      return { metric: round(lost * 100), unit: "% of donut missing", pass: lost < 0.03 };
    }
    const caps = await page.evaluate(() => [...document.querySelectorAll('[data-testid="seg"]')].every((e) => getComputedStyle(e).strokeLinecap === "round"));
    return { metric: open.length, unit: `open gaps of ${c.params.segments}`, detail: { roundCaps: caps, gapPx: round(Math.min(...open, Infinity)) }, pass: open.length === c.params.segments && (caps || !c.params.requireRound) };
  },

  async eyes(page) {
    const img = await pixels(page, 2);
    const eyes = (await rects(page, "avatar")).map((a) => {
      const hits = [];
      for (let y = a.y; y < a.b; y += 0.5) for (let x = a.x; x < a.r; x += 0.5) {
        const p = img.at(x, y);
        if (p && p[2] > 190 && p[0] < 90 && p[1] < 140) hits.push([x, y]);
      }
      if (hits.length < 8) return null;
      const mid = (Math.min(...hits.map((h) => h[0])) + Math.max(...hits.map((h) => h[0]))) / 2;
      const mean = (s, k) => s.reduce((t, h) => t + h[k], 0) / s.length;
      const L = hits.filter((h) => h[0] < mid), R = hits.filter((h) => h[0] >= mid);
      return { y: mean(hits, 1) - a.y, gap: mean(R, 0) - mean(L, 0), cx: mid - a.cx };
    });
    if (eyes.some((e) => !e)) return { metric: null, unit: "px", detail: "eyes not visible in every avatar", pass: false };
    const dy = spread(eyes.map((e) => e.y)), dg = spread(eyes.map((e) => e.gap));
    return { metric: round(Math.max(dy, dg)), unit: "px eye height/spacing drift", detail: { height: round(dy), spacing: round(dg) }, pass: dy <= 2 && dg <= 2 && eyes.every((e) => e.gap >= 12) };
  },

  async qr(page) {
    const mods = await rects(page, "module");
    if (mods.length < 150) return { metric: 0, unit: "modules of quiet zone", detail: `${mods.length} module elements`, pass: false };
    const x0 = Math.min(...mods.map((m) => m.x)), x1 = Math.max(...mods.map((m) => m.r));
    const y0 = Math.min(...mods.map((m) => m.y)), y1 = Math.max(...mods.map((m) => m.b));
    const u = (x1 - x0) / 21, img = await pixels(page, 2);
    const light = (x, y) => { const p = img.at(x, y); return p && 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2] >= 200; };
    const reach = (fx, fy) => {
      let worst = Infinity;
      for (let i = 0; i <= 20; i++) {
        let d = 0.5;
        while (d < 8 * u && light(fx(i / 20, d), fy(i / 20, d))) d += 0.5;
        worst = Math.min(worst, d);
      }
      return worst / u;
    };
    const w = x1 - x0, h = y1 - y0;
    const sides = [
      reach((t, d) => x0 - d, (t) => y0 + t * h), reach((t, d) => x1 + d, (t) => y0 + t * h),
      reach((t) => x0 + t * w, (t, d) => y0 - d), reach((t) => x0 + t * w, (t, d) => y1 + d),
    ];
    const q = Math.min(...sides);
    return { metric: round(q), unit: "modules of quiet zone", pass: q >= 3.85 };
  },

  async pivot(page) {
    const seen = [];
    for (let a = 0; a < 360; a += 30) {
      await page.evaluate((a) => {
        const s = document.querySelector('[data-testid="angle"]');
        s.value = String(a);
        s.dispatchEvent(new Event("input", { bubbles: true }));
        s.dispatchEvent(new Event("change", { bubbles: true }));
      }, a);
      await page.waitForTimeout(40);
      const f = (await rects(page, "face")).filter((r) => r.w + r.h > 1);
      if (!f.length) return { metric: null, unit: "px", detail: "no faces", pass: false };
      const l = Math.min(...f.map((r) => r.x)), r = Math.max(...f.map((r) => r.r));
      seen.push({ cx: (l + r) / 2, w: r - l });
    }
    const drift = spread(seen.map((s) => s.cx)), turns = spread(seen.map((s) => s.w));
    return { metric: round(drift), unit: "px sideways drift over 360°", detail: { widthChange: round(turns) }, pass: drift <= 8 && turns >= 15 };
  },
};

export async function grade(browser, c, file, shot) {
  const ctx = await browser.newContext({ viewport: { width: viewport[0], height: viewport[1] }, deviceScaleFactor: 2 });
  try {
    const page = await ctx.newPage(), errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.goto(pathToFileURL(resolve(file)).href, { waitUntil: "load", timeout: 15000 });
    await page.waitForTimeout(200);
    if (shot) await page.screenshot({ path: shot });
    const missing = [];
    for (const [id, n] of Object.entries(c.counts)) {
      const got = await page.locator(`[data-testid="${id}"]`).count();
      if (n === null ? got < 1 : got !== n) missing.push(`${id}: ${got}/${n ?? "1+"}`);
    }
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    let probe = { metric: null, unit: "", pass: false };
    if (!missing.length) probe = await probes[c.rule](page, c).catch((e) => ({ metric: null, unit: "", detail: "probe: " + e.message.slice(0, 160), pass: false }));
    const intact = !errors.length && !missing.length && overflow <= 2;
    return { case_id: c.id, rule: c.rule, mode: c.mode, pass: intact && probe.pass, rule_ok: probe.pass, intact, missing, errors, overflow_px: Math.max(0, overflow), metric: probe.metric, unit: probe.unit, detail: probe.detail };
  } finally {
    await ctx.close();
  }
}

const apply = (html, edits) => edits.reduce((h, [a, b]) => {
  if (!h.includes(a)) throw new Error(`patch target missing: ${a.slice(0, 60)}`);
  return h.replace(a, () => b);
}, html);

async function selfTest(browser) {
  const dir = mkdtempSync(join(tmpdir(), "ui-geometry-"));
  let bad = 0;
  try {
    cpSync(join(DATA, "portraits"), join(dir, "portraits"), { recursive: true });
    const jobs = cases.filter((k) => k.file).flatMap((c) => {
      const html = readFileSync(join(DATA, c.file), "utf8"), trap = c.mode === "trap";
      return [
        { c, kind: "broken", page: trap ? apply(html, c.naive) : html, want: false },
        { c, kind: "correct", page: trap ? html : apply(html, c.patch), want: true },
        ...(c.also_correct ? [{ c, kind: "variant", page: apply(html, [...c.patch, ...c.also_correct]), want: true }] : []),
      ];
    });
    const worker = async () => {
      for (let j = jobs.shift(); j; j = jobs.shift()) {
        const f = join(dir, `${j.c.id}-${j.kind}.html`);
        writeFileSync(f, j.page);
        const r = await grade(browser, j.c, f);
        const ok = r.pass === j.want && r.intact;
        bad += !ok;
        console.log(`${ok ? "ok " : "BAD"} ${j.c.id.padEnd(14)} ${j.kind.padEnd(8)} pass=${r.pass} ${r.metric} ${r.unit} ${ok ? "" : JSON.stringify(r)}`);
      }
    };
    await Promise.all(Array.from({ length: 5 }, worker));
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
  return bad;
}

const [arg, file, flag, shot] = process.argv.slice(2);
const browser = await launchChromium();
let code = 0;
try {
  if (arg === "--self-test") code = (await selfTest(browser)) ? 1 : 0;
  else if (arg === "--serve") {
    for await (const line of createInterface({ input: process.stdin })) {
      const { id, file, shot } = JSON.parse(line);
      const out = await grade(browser, cases.find((k) => k.id === id), file, shot).catch((e) => ({ error: `grader: ${e.message.slice(0, 200)}` }));
      console.log(JSON.stringify(out));
    }
  } else {
    const c = cases.find((k) => k.id === arg);
    if (!c || !file) throw new Error("usage: grade_ui_geometry.mjs <case-id> <page.html> [--shot out.png] | --self-test");
    console.log(JSON.stringify(await grade(browser, c, file, flag === "--shot" ? shot : null)));
  }
} finally {
  await browser.close();
}
process.exit(code);
