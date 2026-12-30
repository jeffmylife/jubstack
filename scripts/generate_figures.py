#!/usr/bin/env python3
"""
generate_figures.py — Zero-dependency SVG figure generator for Jubstack documentation.

Reads real evaluation artifacts in `evals/results/` and `skills/ui-craft/data/reference-61.json`
to emit four crisp, reproducible editorial SVGs under `assets/figures/`.
"""

from __future__ import annotations

import html
import json
import math
import pathlib
import sys
from typing import Any, Dict, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "figures"

# Shared editorial dark-slate palette (crisp on both GitHub light & dark backgrounds)
BG = "#0D1117"
PANEL = "#161B22"
PANEL_ALT = "#1C2330"
BORDER = "#2B3442"
GRID = "#222A36"
INK = "#EDF2F7"
MUTED = "#8B95A5"
SUBTLE = "#637083"
EMERALD = "#2DD4BF"
EMERALD_DIM = "#134E4A"
SKY = "#60A5FA"
SKY_DIM = "#1E3A5F"
AMBER = "#F59E0B"
AMBER_DIM = "#452A0A"
ROSE = "#FB7185"
ROSE_DIM = "#4C1D2A"
VIOLET = "#A78BFA"

FONT_SANS = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def svg_wrap(w: int, h: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f'  <defs>\n'
        f'    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">\n'
        f'      <stop offset="0%" stop-color="#0D1117"/>\n'
        f'      <stop offset="100%" stop-color="#101723"/>\n'
        f'    </linearGradient>\n'
        f'  </defs>\n'
        f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#bgGrad)" stroke="{BORDER}"/>\n'
        f'{body}\n'
        f'</svg>\n'
    )


def text(
    x: float,
    y: float,
    s: str,
    *,
    size: int = 13,
    weight: str = "400",
    fill: str = INK,
    anchor: str = "start",
    mono: bool = False,
    letter_spacing: str = "",
) -> str:
    ff = FONT_MONO if mono else FONT_SANS
    ls = f' letter-spacing="{letter_spacing}"' if letter_spacing else ""
    return (
        f'  <text x="{x:.1f}" y="{y:.1f}" font-family="{ff}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{ls}>{esc(s)}</text>'
    )


def pill(
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    *,
    bg: str,
    stroke: str,
    fg: str,
    size: int = 11,
) -> str:
    return "\n".join(
        [
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{bg}" stroke="{stroke}" stroke-width="1"/>',
            text(x + w / 2, y + h / 2 + size * 0.35, label, size=size, weight="600", fill=fg, anchor="middle", mono=True),
        ]
    )


# ---------------------------------------------------------------------------
# Figure 1: The Jubstack Mental Model (Soft Above, Hard Below)
# ---------------------------------------------------------------------------
def build_fig1_mental_model() -> str:
    w, h = 960, 455
    parts: List[str] = []

    # Header
    parts.append(text(32, 42, "THE JUBSTACK MENTAL MODEL", size=11, weight="700", fill=EMERALD, mono=True, letter_spacing="0.1em"))
    parts.append(text(32, 68, "Soft Above, Hard Below — Three Layers", size=21, weight="700", fill=INK))
    parts.append(text(32, 90, "Let models scale on fluid judgment; put hard guarantees, perception physics, and empirical tests at the boundary.", size=13, fill=MUTED))

    # Band 1: Soft / Fluid Above
    b1_y, b1_h = 112, 94
    parts.append(f'  <rect x="32" y="{b1_y}" width="896" height="{b1_h}" rx="10" fill="{PANEL}" stroke="{SKY}" stroke-opacity="0.45"/>')
    parts.append(f'  <rect x="32" y="{b1_y}" width="5" height="{b1_h}" rx="2.5" fill="{SKY}"/>')
    parts.append(text(54, b1_y + 27, "1 · FLUID ABOVE", size=11, weight="700", fill=SKY, mono=True, letter_spacing="0.08em"))
    parts.append(text(182, b1_y + 27, "Judgment, framing & compounding knowledge — improves every model generation", size=13, weight="600", fill=INK))
    parts.append(text(54, b1_y + 47, "Avoid freezing heuristics into rigid UIs or pipelines. Challenge assumptions early, zoom out on bugs, and compound raw notes into a wiki.", size=12, fill=MUTED))
    b1_skills = [
        ("bitter-lesson", 122),
        ("zoom-out", 96),
        ("stress-test", 108),
        ("llm-wiki", 94),
        ("via-negativa", 118),
        ("antifragile", 110),
        ("code-craft", 104),
    ]
    cx = 54.0
    for name, pw in b1_skills:
        parts.append(pill(cx, b1_y + 58, pw, 25, name, bg=SKY_DIM, stroke=SKY, fg="#CFE6FF"))
        cx += pw + 10

    # Downward/waist connector cues
    for ax in (300, 480, 660):
        parts.append(f'  <line x1="{ax}" y1="{b1_y + b1_h}" x2="{ax}" y2="{b1_y + b1_h + 18}" stroke="{BORDER}" stroke-width="1.5" stroke-dasharray="3,3"/>')

    # Band 2: The Narrow Waist (indented visually like an hourglass waist!)
    b2_x, b2_w, b2_y, b2_h = 84, 792, 224, 96
    parts.append(f'  <rect x="{b2_x}" y="{b2_y}" width="{b2_w}" height="{b2_h}" rx="10" fill="#102527" stroke="{EMERALD}" stroke-width="1.4"/>')
    parts.append(f'  <rect x="{b2_x}" y="{b2_y}" width="5" height="{b2_h}" rx="2.5" fill="{EMERALD}"/>')
    parts.append(text(b2_x + 22, b2_y + 27, "2 · THE NARROW WAIST", size=11, weight="700", fill=EMERALD, mono=True, letter_spacing="0.08em"))
    parts.append(text(b2_x + 195, b2_y + 27, "One governed door, deterministic sensors & sub-second System-One vetoes", size=13, weight="600", fill=INK))
    parts.append(text(b2_x + 22, b2_y + 47, "Hard promises never rely on prompts behaving: seal effects & credentials, measure UI pixels with Playwright, route fast with code vetoes.", size=12, fill="#B2DBD6"))
    b2_skills = [
        ("narrow-waist", 120),
        ("waist-audit", 110),
        ("ui-craft", 92),
        ("decision-models", 136),
        ("entropy-sweep", 124),
    ]
    cx = b2_x + 22.0
    for name, pw in b2_skills:
        parts.append(pill(cx, b2_y + 59, pw, 25, name, bg=EMERALD_DIM, stroke=EMERALD, fg="#CCFBF1"))
        cx += pw + 10

    # Downward connector cues
    for ax in (300, 480, 660):
        parts.append(f'  <line x1="{ax}" y1="{b2_y + b2_h}" x2="{ax}" y2="{b2_y + b2_h + 18}" stroke="{BORDER}" stroke-width="1.5" stroke-dasharray="3,3"/>')

    # Band 3: Empirical Verification & Discipline
    b3_y, b3_h = 338, 94
    parts.append(f'  <rect x="32" y="{b3_y}" width="896" height="{b3_h}" rx="10" fill="{PANEL}" stroke="{AMBER}" stroke-opacity="0.45"/>')
    parts.append(f'  <rect x="32" y="{b3_y}" width="5" height="{b3_h}" rx="2.5" fill="{AMBER}"/>')
    parts.append(text(54, b3_y + 27, "3 · EMPIRICAL PROOF", size=11, weight="700", fill=AMBER, mono=True, letter_spacing="0.08em"))
    parts.append(text(210, b3_y + 27, "Measure behavioral lift, isolate cold reviewers & prevent reward hacking", size=13, weight="600", fill=INK))
    parts.append(text(54, b3_y + 47, "Paired controls over OOD splits, fast Jev trigger linting, blind cross-model juries, and immutable conformance oracles for agent loops.", size=12, fill=MUTED))
    b3_skills = [
        ("skill-design", 112),
        ("experiments", 112),
        ("cold-jury", 96),
        ("verifier-loop", 122),
    ]
    cx = 54.0
    for name, pw in b3_skills:
        parts.append(pill(cx, b3_y + 58, pw, 25, name, bg=AMBER_DIM, stroke=AMBER, fg="#FDE68A"))
        cx += pw + 10

    # Right-side subtle badge on Band 3
    parts.append(text(906, b3_y + 74, "first-party · MIT", size=11, fill=SUBTLE, anchor="end", mono=True))

    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# Figure 2: Stage-1 Trigger Geometry (12 skills, real Jev 1.14.0 results)
# ---------------------------------------------------------------------------
def build_fig2_trigger_geometry() -> str:
    base = json.loads((ROOT / "evals/results/trigger_eval_v1_baseline.json").read_text())
    latest = json.loads((ROOT / "evals/results/trigger_eval_latest.json").read_text())
    s0 = base["summary"]["per_skill"]
    s1 = latest["summary"]["per_skill"]
    ov = latest["summary"]["overall"]
    ood = latest["summary"]["by_split"]["ood_heldout"]

    w, h = 960, 480
    parts: List[str] = []

    parts.append(text(32, 40, "STAGE 1 · TRIGGER GEOMETRY (JEV 1.14.0)", size=11, weight="700", fill=SKY, mono=True, letter_spacing="0.1em"))
    parts.append(text(32, 65, "Two-Probe Catalog Audit: Cutting Magnetic Leakage Without Hurting Recall", size=20, weight="700", fill=INK))

    # KPI strip
    kpis = [
        ("TOP-1 ROUTING", f"{ov['top1_acc']*100:.1f}%", f"OOD held-out: {ood['top1_acc']*100:.1f}%", EMERALD),
        ("ROUTING ENTROPY", f"{latest['summary']['H_S_given_X_bits']:.3f} b", "0 = crisp · 1.0 = coin flip", SKY),
        ("MUTUAL INFO I(X;S)", f"{latest['summary']['MI_bits']:.2f} b", f"across {latest['catalog_size']} skills + none", VIOLET),
        ("FULL AUDIT COST", f"${latest['summary']['total_cost_usd']:.4f}", f"{ov['n']} calls · {latest['summary']['median_ms']}ms med", AMBER),
    ]
    kw = 214
    for i, (lbl, val, sub, col) in enumerate(kpis):
        kx = 32 + i * (kw + 13.3)
        parts.append(f'  <rect x="{kx:.1f}" y="82" width="{kw}" height="64" rx="8" fill="{PANEL}" stroke="{BORDER}"/>')
        parts.append(text(kx + 14, 100, lbl, size=10, weight="600", fill=MUTED, mono=True, letter_spacing="0.06em"))
        parts.append(text(kx + 14, 123, val, size=19, weight="700", fill=col, mono=True))
        parts.append(text(kx + 14, 138, sub, size=10.5, fill=MUTED))

    # Left Panel: Magnetic Boolean Leakage (Before vs After)
    lx, ly, lw, lh = 32, 162, 444, 294
    parts.append(f'  <rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    parts.append(text(lx + 16, ly + 26, "Independent Boolean FPs (P ≥ 0.50 on non-target prompts)", size=12.5, weight="600", fill=INK))
    # Legend
    parts.append(f'  <rect x="{lx+16}" y="{ly+36}" width="10" height="8" rx="2" fill="{ROSE}" fill-opacity="0.55"/>')
    parts.append(text(lx + 31, ly + 44, "v1-baseline", size=10.5, fill=MUTED))
    parts.append(f'  <rect x="{lx+106}" y="{ly+36}" width="10" height="8" rx="2" fill="{EMERALD}"/>')
    parts.append(text(lx + 121, ly + 44, "tightened / 0 FP", size=10.5, fill=MUTED))
    parts.append(f'  <rect x="{lx+222}" y="{ly+36}" width="10" height="8" rx="2" fill="{SKY}"/>')
    parts.append(text(lx + 237, ly + 44, "v1.3 unchanged", size=10.5, fill=MUTED))

    # Order: 3 tightened skills first, then cleanest skills, then remaining
    ordered_fp = [
        "bitter-lesson",
        "zoom-out",
        "stress-test",
        "verifier-loop",
        "narrow-waist",
        "skill-design",
        "decision-models",
        "experiments",
        "cold-jury",
        "waist-audit",
        "llm-wiki",
        "ui-craft",
    ]
    max_fp = 42.0
    bar_x = lx + 126
    bar_w = 232
    for idx, name in enumerate(ordered_fp):
        ry = ly + 62 + idx * 18.8
        edited = name in ("bitter-lesson", "zoom-out", "stress-test")
        fp0 = s0[name]["fp_bool_ge_050"] if name in s0 else None
        fp1 = s1[name]["fp_bool_ge_050"]
        lbl = f"{name}*" if edited else name
        parts.append(text(lx + 16, ry + 9, lbl, size=10.5, weight="600" if edited else "400", fill=INK if edited else MUTED, mono=True))
        if fp0 is not None:
            w0 = (fp0 / max_fp) * bar_w
            parts.append(f'  <rect x="{bar_x}" y="{ry:.1f}" width="{bar_w}" height="5.5" rx="2" fill="{PANEL_ALT}"/>')
            parts.append(f'  <rect x="{bar_x}" y="{ry:.1f}" width="{w0:.1f}" height="5.5" rx="2" fill="{ROSE}" fill-opacity="0.65"/>')
            w1 = (fp1 / max_fp) * bar_w
            parts.append(f'  <rect x="{bar_x}" y="{ry+6.5:.1f}" width="{bar_w}" height="5.5" rx="2" fill="{PANEL_ALT}"/>')
            parts.append(f'  <rect x="{bar_x}" y="{ry+6.5:.1f}" width="{w1:.1f}" height="5.5" rx="2" fill="{EMERALD if edited else SKY}"/>')
            val_txt = f"{fp0} → {fp1}"
            val_col = EMERALD if edited else MUTED
        else:
            w1 = (fp1 / max_fp) * bar_w
            parts.append(f'  <rect x="{bar_x}" y="{ry+3:.1f}" width="{bar_w}" height="6" rx="2" fill="{PANEL_ALT}"/>')
            parts.append(f'  <rect x="{bar_x}" y="{ry+3:.1f}" width="{max(w1, 2 if fp1==0 else w1):.1f}" height="6" rx="2" fill="{EMERALD if fp1==0 else SKY}"/>')
            val_txt = f"new: {fp1}"
            val_col = EMERALD if fp1 == 0 else SKY
        parts.append(text(lx + lw - 14, ry + 10, val_txt, size=10.5, weight="600" if edited or fp1 == 0 else "400", fill=val_col, anchor="end", mono=True))

    # Right Panel: Choice Decision Margin & Routing Entropy (all 12 skills)
    rx, ry0, rw, rh = 492, 162, 436, 294
    parts.append(f'  <rect x="{rx}" y="{ry0}" width="{rw}" height="{rh}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    parts.append(text(rx + 16, ry0 + 26, "Per-Skill Choice Margin & Entropy H(S|x) (v1.3 · 12 skills)", size=12.5, weight="600", fill=INK))
    parts.append(text(rx + 16, ry0 + 44, "Margin = P(expected) − max P(wrong) · 10 of 12 skills hit +0.98 to +1.00", size=10.5, fill=MUTED))

    sorted_m = sorted(s1.items(), key=lambda kv: (-kv[1]["mean_margin"], kv[0]))
    mb_x = rx + 126
    mb_w = 196
    for idx, (name, st) in enumerate(sorted_m):
        y = ry0 + 62 + idx * 18.8
        m = st["mean_margin"]
        ent = st["mean_entropy_bits"]
        col = EMERALD if m >= 0.95 else (SKY if m >= 0.85 else AMBER)
        parts.append(text(rx + 16, y + 9, name, size=10.5, fill=INK if m >= 0.95 else MUTED, mono=True))
        parts.append(f'  <rect x="{mb_x}" y="{y+1.5:.1f}" width="{mb_w}" height="9" rx="3" fill="{PANEL_ALT}"/>')
        parts.append(f'  <rect x="{mb_x}" y="{y+1.5:.1f}" width="{max(0.0, m) * mb_w:.1f}" height="9" rx="3" fill="{col}"/>')
        parts.append(text(rx + rw - 14, y + 9.5, f"+{m:.2f} · H={ent:.2f}", size=10.5, fill=INK if m >= 0.95 else AMBER, anchor="end", mono=True))

    parts.append(text(32, 470, "*Descriptions tightened using dev split diagnostics only; OOD held-out prompts untouched. Source: evals/results/trigger_eval_latest.json", size=10, fill=SUBTLE))
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# Figure 4: Empirical UI Perception Physics (reference-61.json, 61 real apps)
# ---------------------------------------------------------------------------
def build_fig4_ui_craft() -> str:
    ref = json.loads((ROOT / "skills/ui-craft/data/reference-61.json").read_text())
    screens = ref["screens"]
    cuts = ref["cuts"]
    med = ref["medians"]

    w, h = 960, 470
    parts: List[str] = []

    parts.append(text(32, 40, "UI CRAFT · EMPIRICAL PERCEPTION PHYSICS (61 REAL WEB APPS)", size=11, weight="700", fill=ROSE, mono=True, letter_spacing="0.1em"))
    parts.append(text(32, 65, "Why AI UIs Feel Loud and Legacy Tools Feel Caged — Measured in Pixels", size=20, weight="700", fill=INK))
    parts.append(text(32, 87, "1440×900@1x Playwright sensor calibration across 27 admired apps, 26 legacy enterprise tools, and 8 complex AI builds (AUC 0.949 OOS).", size=12.5, fill=MUTED))

    # Plot area (Left: x=32..662, y=108..438)
    px, py, pw, ph = 84, 122, 570, 290
    parts.append(f'  <rect x="32" y="106" width="640" height="338" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')

    x_max, y_max = 80.0, 56.0

    def sx(v: float) -> float:
        return px + (min(max(v, 0.0), x_max) / x_max) * pw

    def sy(v: float) -> float:
        return py + ph - (min(max(v, 0.0), y_max) / y_max) * ph

    # Shaded Calm Masterwork Zone (Cage <= 27.1, Bold <= 13.7%)
    calm_w = sx(cuts["cage"]) - px
    calm_h = (py + ph) - sy(cuts["bold"])
    parts.append(f'  <rect x="{px}" y="{sy(cuts["bold"]):.1f}" width="{calm_w:.1f}" height="{calm_h:.1f}" fill="{EMERALD}" fill-opacity="0.11" stroke="{EMERALD}" stroke-opacity="0.35" stroke-width="1"/>')

    # Grid lines
    for xv in (0, 15, 30, 45, 60, 75):
        gx = sx(xv)
        parts.append(f'  <line x1="{gx:.1f}" y1="{py}" x2="{gx:.1f}" y2="{py+ph}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(text(gx, py + ph + 16, str(xv), size=10, fill=MUTED, anchor="middle", mono=True))
    for yv in (0, 10, 20, 30, 40, 50):
        gy = sy(yv)
        parts.append(f'  <line x1="{px}" y1="{gy:.1f}" x2="{px+pw}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(text(px - 8, gy + 3.5, f"{yv}%", size=10, fill=MUTED, anchor="end", mono=True))

    # Axis titles
    parts.append(text(px + pw / 2, py + ph + 33, "pxCageEnergy  (Σ border length × APCA contrast / area)", size=11, weight="600", fill=MUTED, anchor="middle"))
    parts.append(
        f'  <text x="48" y="{py + ph/2:.1f}" font-family="{FONT_SANS}" font-size="11" font-weight="600" '
        f'fill="{MUTED}" text-anchor="middle" transform="rotate(-90 48 {py + ph/2:.1f})">boldShare (% chars fw ≥ 600)</text>'
    )

    # Cutoff dashed lines
    cx_cage = sx(cuts["cageTail"])
    cy_bold = sy(cuts["bold"])
    parts.append(f'  <line x1="{px}" y1="{cy_bold:.1f}" x2="{px+pw}" y2="{cy_bold:.1f}" stroke="{ROSE}" stroke-width="1.2" stroke-dasharray="5,4" stroke-opacity="0.8"/>')
    parts.append(text(px + pw - 4, cy_bold - 6, "Emphasis cutoff: 13.7% bold", size=9.5, weight="600", fill=ROSE, anchor="end", mono=True))

    parts.append(f'  <line x1="{cx_cage:.1f}" y1="{py}" x2="{cx_cage:.1f}" y2="{py+ph}" stroke="{AMBER}" stroke-width="1.2" stroke-dasharray="5,4" stroke-opacity="0.8"/>')
    parts.append(text(cx_cage + 6, py + 13, "Cage P90: 46.4", size=9.5, weight="600", fill=AMBER, mono=True))

    # Plot points
    for s in screens:
        x = sx(s["pxCageEnergy"])
        y = sy(s["boldShare"])
        g = s["group"]
        if g == "M":
            parts.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4.6" fill="{EMERALD}" fill-opacity="0.88" stroke="{BG}" stroke-width="1.1"/>')
        elif g == "C":
            parts.append(f'  <rect x="{x-4.0:.1f}" y="{y-4.0:.1f}" width="8.0" height="8.0" rx="1.5" fill="{AMBER}" fill-opacity="0.82" stroke="{BG}" stroke-width="1.1"/>')
        else:
            r = 5.6
            pts = f"{x:.1f},{y-r:.1f} {x+r:.1f},{y:.1f} {x:.1f},{y+r:.1f} {x-r:.1f},{y:.1f}"
            parts.append(f'  <polygon points="{pts}" fill="{ROSE}" fill-opacity="0.95" stroke="{BG}" stroke-width="1.1"/>')

    # Clean non-overlapping callout badge for Calm Masterwork Zone (placed in open upper-right quadrant? No, clean badge right above the zone at x=292, y=18%)
    parts.append(f'  <line x1="{sx(24):.1f}" y1="{sy(14):.1f}" x2="{sx(31):.1f}" y2="{sy(19.5):.1f}" stroke="{EMERALD}" stroke-width="1" stroke-opacity="0.7"/>')
    parts.append(f'  <rect x="{sx(31):.1f}" y="{sy(23.5):.1f}" width="166" height="30" rx="5" fill="{BG}" fill-opacity="0.9" stroke="{EMERALD}" stroke-opacity="0.55"/>')
    parts.append(text(sx(31) + 8, sy(23.5) + 12.5, "CALM MASTERWORK ZONE", size=9, weight="700", fill=EMERALD, mono=True))
    parts.append(text(sx(31) + 8, sy(23.5) + 24, "88.9% admired → STOP / POLISH", size=9, fill="#9FEAE0"))

    # Hand-placed crisp landmark labels (verified non-overlapping)
    by_id = {s["id"]: s for s in screens}
    landmarks = [
        ("m-grafana-2", "Grafana", 0, -10, "middle", EMERALD),
        ("c-bugzilla-list", "Bugzilla", -9, -6, "end", AMBER),
        ("c-swagger", "Swagger", 8, 3, "start", AMBER),
        ("c-gerrit", "Gerrit", 8, -7, "start", AMBER),
        ("a-raw-claude-workflow", "Raw AI build", -6, -10, "end", ROSE),
        ("a-ablation-v3-compiler", "AI clutter build", 0, -11, "middle", ROSE),
    ]
    for sid, label, dx, dy, anchor, col in landmarks:
        if sid not in by_id:
            continue
        s = by_id[sid]
        x, y = sx(s["pxCageEnergy"]), sy(s["boldShare"])
        parts.append(text(x + dx, y + dy, label, size=10, weight="600", fill=col, anchor=anchor))

    # Right Side Panel: Legend + Cohort Medians + Anti-Goodhart Veto
    rx, ry, rw, rh = 688, 106, 240, 338
    parts.append(f'  <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    parts.append(text(rx + 16, ry + 26, "COHORTS (N = 61)", size=10.5, weight="700", fill=MUTED, mono=True, letter_spacing="0.08em"))

    # Legend items
    parts.append(f'  <circle cx="{rx+22}" cy="{ry+46}" r="4.8" fill="{EMERALD}"/>')
    parts.append(text(rx + 35, ry + 50, "Masterworks (n = 27)", size=11.5, weight="600", fill=INK))
    parts.append(f'  <rect x="{rx+17.8}" y="{ry+62.8}" width="8.4" height="8.4" rx="1.5" fill="{AMBER}"/>')
    parts.append(text(rx + 35, ry + 71, "Legacy Enterprise (n = 26)", size=11.5, weight="600", fill=INK))
    dpx, dpy = rx + 22, ry + 88
    parts.append(f'  <polygon points="{dpx},{dpy-5.5} {dpx+5.5},{dpy} {dpx},{dpy+5.5} {dpx-5.5},{dpy}" fill="{ROSE}"/>')
    parts.append(text(rx + 35, ry + 92, "Complex AI Builds (n = 8)", size=11.5, weight="600", fill=INK))

    parts.append(f'  <line x1="{rx+16}" y1="{ry+108}" x2="{rx+rw-16}" y2="{ry+108}" stroke="{BORDER}"/>')
    parts.append(text(rx + 16, ry + 128, "COHORT MEDIANS", size=10.5, weight="700", fill=MUTED, mono=True, letter_spacing="0.08em"))

    rows = [
        ("boldShare", f"{med['M']['boldShare']:.1f}%", f"{med['C']['boldShare']:.1f}%", f"{med['A']['boldShare']:.1f}%"),
        ("pxCageEnergy", f"{med['M']['pxCageEnergy']:.1f}", f"{med['C']['pxCageEnergy']:.1f}", f"{med['A']['pxCageEnergy']:.1f}"),
        ("pxRuleLen", f"{med['M']['pxRuleLen']/1000:.1f}k", f"{med['C']['pxRuleLen']/1000:.1f}k", f"{med['A']['pxRuleLen']/1000:.1f}k"),
        ("inflation3", f"{med['M']['inflation3']:.1f}", f"{med['C']['inflation3']:.1f}", f"{med['A']['inflation3']:.1f}"),
    ]
    # Header row
    parts.append(text(rx + 16, ry + 148, "Metric", size=10, fill=SUBTLE, mono=True))
    parts.append(text(rx + 126, ry + 148, "M", size=10, weight="700", fill=EMERALD, anchor="end", mono=True))
    parts.append(text(rx + 174, ry + 148, "Leg", size=10, weight="700", fill=AMBER, anchor="end", mono=True))
    parts.append(text(rx + 224, ry + 148, "AI", size=10, weight="700", fill=ROSE, anchor="end", mono=True))
    for i, (m_name, mv, cv, av) in enumerate(rows):
        my = ry + 168 + i * 22
        parts.append(text(rx + 16, my, m_name, size=10.5, fill=MUTED, mono=True))
        parts.append(text(rx + 126, my, mv, size=10.5, weight="600", fill=EMERALD, anchor="end", mono=True))
        parts.append(text(rx + 174, my, cv, size=10.5, fill=AMBER, anchor="end", mono=True))
        parts.append(text(rx + 224, my, av, size=10.5, weight="700", fill=ROSE, anchor="end", mono=True))

    parts.append(f'  <line x1="{rx+16}" y1="{ry+248}" x2="{rx+rw-16}" y2="{ry+248}" stroke="{BORDER}"/>')
    parts.append(text(rx + 16, ry + 268, "ANTI-GOODHART VETO", size=10.5, weight="700", fill=EMERALD, mono=True, letter_spacing="0.06em"))
    parts.append(text(rx + 16, ry + 286, "Exit 2 rollback on deleted", size=11, fill=MUTED))
    parts.append(text(rx + 16, ry + 302, "controls, broken card closure,", size=11, fill=MUTED))
    parts.append(text(rx + 16, ry + 318, "bleached badges, or P0 bugs.", size=11, fill=MUTED))

    parts.append(text(32, 460, "Source: skills/ui-craft/data/reference-61.json · Regenerated deterministically via scripts/generate_figures.py", size=10, fill=SUBTLE))

    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# Figure 5: entropy-sweep (collapse -> gate -> inversion loop, plus the evidence)
# ---------------------------------------------------------------------------
# Transcribed from evals/REPORT.md section 5 (Phases 2 and 3), which has no JSON artifact.
# Sensor rows: name, detail, held-out AUC, (worst reported modality AUC, label) or None.
SWEEP_SENSORS = [
    ("Lexical Vendi", "word shingles", 0.55, None),
    ("Text embeddings", "text-embedding-3-small", 0.62, (0.12, "0.12 on code")),
    ("Hand-coded heuristics", "per-modality rules", 0.75, (0.44, "0.44 on code")),
    ("Jev collapse sensor", "jev-1.16.0", 1.00, None),
]
SWEEP_GATE = 0.805
SWEEP_ADMIRED = {"median": 0.175, "worst": 0.76}
SWEEP_COLLAPSED = {"median": 0.975, "worst": 0.87}
SWEEP_RESTRAINT = [("bare, 11/18", 11 / 18 * 100, "61%"), ("sensor, 18/18", 100.0, "100%")]
SWEEP_RESKIN = [("bare", 14.6, "14.6%"), ("skill", 2.4, "2.4%"), ("hetero", 0.0, "0.0%")]


def arrow(points: List[Tuple[float, float]], color: str) -> str:
    """Axis-aligned polyline with rounded corners and a solid head at the last point."""
    head, r = 7.0, 10.0
    (px, py), (ex, ey) = points[-2], points[-1]
    ux, uy = (ex > px) - (ex < px), (ey > py) - (ey < py)
    pts = points[:-1] + [(ex - ux * head, ey - uy * head)]
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for (ax, ay), (bx, by), (cx, cy) in zip(pts, pts[1:], pts[2:]):
        ix, iy = (bx > ax) - (bx < ax), (by > ay) - (by < ay)
        ox, oy = (cx > bx) - (cx < bx), (cy > by) - (cy < by)
        d += f" L{bx - ix * r:.1f},{by - iy * r:.1f} Q{bx:.1f},{by:.1f} {bx + ox * r:.1f},{by + oy * r:.1f}"
    d += f" L{pts[-1][0]:.1f},{pts[-1][1]:.1f}"
    bx, by = ex - ux * head, ey - uy * head
    tri = f"{ex:.1f},{ey:.1f} {bx - uy * 4.5:.1f},{by - ux * 4.5:.1f} {bx + uy * 4.5:.1f},{by + ux * 4.5:.1f}"
    return (
        f'  <path d="{d}" fill="none" stroke="{color}" stroke-width="1.6"/>\n'
        f'  <polygon points="{tri}" fill="{color}"/>'
    )


def basin_scene(x: float, cards: List[Tuple[str, str]], homes: List[int], color: str) -> str:
    """Three labelled proposals dropped onto one fixed three-basin landscape.

    `homes[i]` is the basin that proposal i settles in, so the collapsed and distinct
    scenes differ only in where the balls land, never in the terrain.
    """
    card_y, card_h, card_w, rim, base, r = 146, 42, 82, 214.0, 298, 6.5
    centers = [x + 41, x + 130, x + 219]
    wells = [(centers[0], 40.0, 17.0), (centers[1], 66.0, 28.0), (centers[2], 40.0, 17.0)]

    def ground(gx: float) -> float:
        return rim + sum(dep * math.exp(-(((gx - c) / s) ** 2)) for c, dep, s in wells)

    out: List[str] = []
    curve = " L".join(f"{gx:.1f},{ground(gx):.1f}" for gx in [x + i * 2 for i in range(131)])
    out.append(f'  <path d="M{curve} L{x+260:.1f},{base-8} Q{x+260:.1f},{base} {x+252:.1f},{base} L{x+8:.1f},{base} Q{x:.1f},{base} {x:.1f},{base-8} Z" fill="{PANEL_ALT}"/>')
    out.append(f'  <path d="M{curve}" fill="none" stroke="{SUBTLE}" stroke-width="1.5"/>')

    # Settle each ball: spread co-tenants sideways, then rest them on the terrain or each other.
    placed: List[Tuple[float, float]] = []
    balls: Dict[int, Tuple[float, float]] = {}
    for i in (0, 2, 1):
        mates = [j for j in range(3) if homes[j] == homes[i]]
        bx = centers[homes[i]] + (mates.index(i) - (len(mates) - 1) / 2) * 8.0
        by = rim
        while (
            min(math.hypot(k, by + 0.5 - ground(bx + k)) for k in range(-12, 13)) > r + 1.2
            and all(math.hypot(bx - qx, by + 0.5 - qy) > 2 * r + 1.5 for qx, qy in placed)
        ):
            by += 0.5
        placed.append((bx, by))
        balls[i] = (bx, by)

    for i, (family, label) in enumerate(cards):
        cx, (bx, by) = centers[i], balls[i]
        top = card_y + card_h
        out.append(f'  <path d="M{cx:.1f},{top} C{cx:.1f},{top+26} {bx:.1f},{top+8} {bx:.1f},{by-r:.1f}" fill="none" stroke="{color}" stroke-width="1.3" stroke-opacity="0.75"/>')
        out.append(f'  <rect x="{cx-card_w/2:.1f}" y="{card_y}" width="{card_w}" height="{card_h}" rx="7" fill="{BG}" stroke="{BORDER}"/>')
        out.append(text(cx, card_y + 16, family, size=10, fill=MUTED, anchor="middle", mono=True))
        out.append(text(cx, card_y + 32, label, size=11, weight="600", fill=INK, anchor="middle"))
    for i in range(3):
        bx, by = balls[i]
        out.append(f'  <circle cx="{bx:.1f}" cy="{by:.1f}" r="{r}" fill="{color}"/>')
    for k, (c, _, _) in enumerate(wells):
        if k not in homes:
            out.append(text(c, rim + 62, "empty", size=10, fill=MUTED, anchor="middle"))
    return "\n".join(out)


def build_fig5_entropy_sweep() -> str:
    w, h = 960, 806
    parts: List[str] = []

    parts.append(text(32, 40, "ENTROPY SWEEP · BREAKING MODE COLLAPSE", size=11, weight="700", fill=EMERALD, mono=True, letter_spacing="0.1em"))
    parts.append(text(32, 65, "Three Models, Three Labels, One Idea: Paraphrases Count as One Option", size=20, weight="700", fill=INK))
    parts.append(text(32, 87, "A cheap sensor checks for shared structure. Distinct sets pass untouched; collapsed sets ban the shared idea and retry.", size=12.5, fill=MUTED))

    # ----- Top panel: the loop ------------------------------------------------
    parts.append(f'  <rect x="32" y="106" width="896" height="350" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    ax, mx, bx = 52, 344, 648  # council, audit, survivors
    mid = mx + 136

    parts.append(text(ax, 132, "1 · COUNCIL COLLAPSES", size=11, weight="700", fill=ROSE, mono=True, letter_spacing="0.06em"))
    parts.append(basin_scene(ax, [("Claude", "Momentum"), ("GPT", "Daily streak"), ("Gemini", "Habit chain")], [1, 1, 1], ROSE))
    parts.append(text(ax + 130, 317, "Skip Tuesday. All three reset to zero.", size=11.5, weight="600", fill=INK, anchor="middle"))

    parts.append(text(mx, 132, "2 · AUDIT EVERY PAIR", size=11, weight="700", fill=SKY, mono=True, letter_spacing="0.06em"))
    parts.append(arrow([(ax + 264, 167), (mx - 2, 167)], SKY))
    parts.append(f'  <rect x="{mx}" y="146" width="272" height="62" rx="9" fill="{SKY_DIM}" fill-opacity="0.55" stroke="{SKY}"/>')
    parts.append(text(mid, 171, "Same structure underneath?", size=13.5, weight="700", fill=INK, anchor="middle"))
    parts.append(text(mid, 191, "jev-1.16.0 · $0.0004 per audit", size=10.5, fill="#CFE6FF", anchor="middle", mono=True))

    # Gate diamond with one exit (STOP) and one loop (DISPLACE / EXPAND)
    gy = 262
    parts.append(f'  <line x1="{mid}" y1="208" x2="{mid}" y2="{gy-32}" stroke="{SKY}" stroke-width="1.6"/>')
    parts.append(f'  <polygon points="{mid},{gy-32} {mid+84},{gy} {mid},{gy+32} {mid-84},{gy}" fill="{BG}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>')
    parts.append(text(mid, gy - 3, "max_collision", size=10.5, fill=MUTED, anchor="middle", mono=True))
    parts.append(text(mid, gy + 14, "0.805", size=14, weight="700", fill=INK, anchor="middle", mono=True))

    parts.append(arrow([(mid + 84, gy), (bx - 2, gy)], EMERALD))
    parts.append(text(604, gy - 9, "< 0.805", size=10.5, weight="600", fill=EMERALD, anchor="middle", mono=True))
    parts.append(pill(579, gy + 10, 50, 21, "STOP", bg=EMERALD_DIM, stroke=EMERALD, fg="#CCFBF1"))

    parts.append(arrow([(mid, gy + 32), (mid, 348)], AMBER))
    parts.append(text(mid - 12, 324, "≥ 0.805", size=10.5, weight="600", fill=AMBER, anchor="end", mono=True))
    parts.append(pill(mid + 12, 309, 124, 21, "DISPLACE / EXPAND", bg=AMBER_DIM, stroke=AMBER, fg="#FDE68A", size=10.5))

    parts.append(f'  <rect x="{mx}" y="350" width="272" height="90" rx="9" fill="{AMBER_DIM}" fill-opacity="0.5" stroke="{AMBER}"/>')
    parts.append(text(mx + 16, 371, "I · ANCHOR INVERSION", size=11, weight="700", fill=AMBER, mono=True, letter_spacing="0.06em"))
    parts.append(text(mx + 16, 390, "Name the shared assumption. Ban it.", size=12.5, weight="600", fill=INK))
    parts.append(text(mx + 16, 409, "Escape valve: if the banned idea still beats", size=11, fill="#D9C9AE"))
    parts.append(text(mx + 16, 424, "a real rival, keep it and steal one upgrade", size=11, fill="#D9C9AE"))

    # Loop back to the council
    parts.append(arrow([(mx, 372), (ax + 130, 372), (ax + 130, 327)], AMBER))
    parts.append(text(ax + 144, 362, "try again, ≤ 2 rounds", size=11, weight="600", fill=AMBER))
    for ny, op, note in ((409, "R+C", "on EXPAND: outside prior art, fresh council"), (427, "W", "on greenfield: one live wildcard slot")):
        parts.append(text(ax, ny, op, size=10.5, weight="700", fill=INK, mono=True))
        parts.append(text(ax + 30, ny, note, size=11, fill=MUTED))

    parts.append(text(bx, 132, "3 · DISTINCT BETS SURVIVE", size=11, weight="700", fill=EMERALD, mono=True, letter_spacing="0.06em"))
    parts.append(basin_scene(bx, [("Claude", "Gym buddy"), ("GPT", "Daily streak"), ("Gemini", "$5 skip fee")], [0, 1, 2], EMERALD))
    parts.append(text(bx + 130, 317, "People, pride, money — zero edits", size=11.5, weight="600", fill=INK, anchor="middle"))
    parts.append(arrow([(bx + 130, 325), (bx + 130, 348)], EMERALD))

    parts.append(f'  <rect x="{bx}" y="350" width="260" height="90" rx="9" fill="#102527" stroke="{EMERALD}"/>')
    parts.append(text(bx + 16, 371, "NORTH-STAR SPLIT", size=11, weight="700", fill=EMERALD, mono=True, letter_spacing="0.06em"))
    parts.append(text(bx + 244, 371, "never averaged", size=11, fill="#B2DBD6", anchor="end"))
    parts.append(f'  <line x1="{bx+130}" y1="385" x2="{bx+130}" y2="427" stroke="{EMERALD}" stroke-opacity="0.4"/>')
    for sx, head, sub in ((bx + 16, "Steal now", "into the core build"), (bx + 146, "Park later", "true rival bets")):
        parts.append(text(sx, 401, head, size=13.5, weight="700", fill=INK))
        parts.append(text(sx, 419, sub, size=11, fill="#B2DBD6"))

    # ----- Bottom left: sensor AUC, drawn as distance from chance ----------------
    py, ph = 472, 300
    parts.append(f'  <rect x="32" y="{py}" width="440" height="{ph}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    parts.append(text(48, py + 26, "Only Jev cleanly separates real from cosmetic diversity", size=13.5, weight="700", fill=INK))
    parts.append(text(48, py + 44, "Held-out AUC, 8 admired vs 8 collapsed sets (reference-32)", size=11, fill=MUTED))

    x0, xw = 202, 200
    top, step, bottom = py + 88, 45, py + 250

    def auc_x(v: float) -> float:
        return x0 + v * xw

    for tick in (0.0, 0.5, 1.0):
        parts.append(f'  <line x1="{auc_x(tick):.1f}" y1="{py+66}" x2="{auc_x(tick):.1f}" y2="{bottom}" stroke="{SUBTLE if tick == 0.5 else BORDER}"/>')
        parts.append(text(auc_x(tick), bottom + 16, f"{tick:.1f}", size=10.5, fill=MUTED, anchor="middle", mono=True))
    parts.append(text(auc_x(0.0), bottom + 32, "inverted", size=10.5, fill=MUTED, anchor="middle"))
    parts.append(text(auc_x(0.5), bottom + 32, "coin flip", size=10.5, fill=MUTED, anchor="middle"))
    parts.append(text(auc_x(1.0), bottom + 32, "perfect", size=10.5, fill=MUTED, anchor="middle"))
    parts.append(f'  <circle cx="53" cy="{bottom+28}" r="4" fill="none" stroke="{ROSE}" stroke-width="1.6"/>')
    parts.append(text(63, bottom + 32, "worst modality", size=10.5, fill=MUTED))

    for i, (name, detail, auc, worst) in enumerate(SWEEP_SENSORS):
        y = top + i * step
        win = auc == 1.0
        col = EMERALD if win else "#94A3B8"
        parts.append(text(48, y, name, size=12, weight="700" if win else "500", fill=INK))
        parts.append(text(48, y + 15, detail, size=10, fill=EMERALD if win else MUTED, mono=True))
        parts.append(f'  <line x1="{auc_x(0.5):.1f}" y1="{y}" x2="{auc_x(auc):.1f}" y2="{y}" stroke="{col}" stroke-width="{4 if win else 3}"/>')
        parts.append(f'  <circle cx="{auc_x(auc):.1f}" cy="{y}" r="{7 if win else 5.5}" fill="{col}"/>')
        parts.append(text(456, y + 5, f"{auc:.2f}", size=15 if win else 13, weight="700", fill=EMERALD if win else INK, anchor="end", mono=True))
        if worst:
            wx = auc_x(worst[0])
            parts.append(f'  <circle cx="{wx:.1f}" cy="{y}" r="4.5" fill="{PANEL}" stroke="{ROSE}" stroke-width="1.8"/>')
            left = worst[0] < 0.25  # keep the note clear of the row label and the coin-flip line
            parts.append(text(wx + (-5 if left else 5), y + 18, worst[1], size=10.5, fill=ROSE, anchor="start" if left else "end"))
        if win:
            parts.append(text(auc_x(1.0) - 5, y + 20, "all four modalities", size=10.5, fill=EMERALD, anchor="end"))

    # ----- Bottom right: gate separation + behavior ----------------------------
    parts.append(f'  <rect x="488" y="{py}" width="440" height="{ph}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    parts.append(text(504, py + 26, "One gate leaves good sets alone and catches copies", size=13.5, weight="700", fill=INK))
    parts.append(text(504, py + 44, "max_collision per set: dot = median, tick = closest call", size=11, fill=MUTED))

    c0, cw = 610, 296
    cy0, cy1 = py + 74, py + 156

    def col_x(v: float) -> float:
        return c0 + v * cw

    gx = col_x(SWEEP_GATE)
    parts.append(f'  <rect x="{c0}" y="{cy0}" width="{gx-c0:.1f}" height="{cy1-cy0}" fill="{EMERALD}" fill-opacity="0.09"/>')
    parts.append(f'  <rect x="{gx:.1f}" y="{cy0}" width="{c0+cw-gx:.1f}" height="{cy1-cy0}" fill="{ROSE}" fill-opacity="0.13"/>')
    parts.append(f'  <line x1="{gx:.1f}" y1="{cy0-5}" x2="{gx:.1f}" y2="{cy1}" stroke="{INK}" stroke-width="1.5"/>')
    parts.append(text(gx, cy0 - 10, "0.805", size=10.5, weight="700", fill=INK, anchor="middle", mono=True))
    parts.append(text(c0, cy0 - 10, "STOP, zero edits", size=10.5, weight="700", fill=EMERALD, mono=True))
    for tick in (0.0, 0.5, 1.0):
        parts.append(text(col_x(tick), cy1 + 15, f"{tick:.1f}", size=10.5, fill=MUTED, anchor="middle", mono=True))

    for y, name, note, d, col in (
        (cy0 + 22, "Admired", "0/8 false alarms", SWEEP_ADMIRED, EMERALD),
        (cy0 + 61, "Collapsed", "8/8 caught", SWEEP_COLLAPSED, ROSE),
    ):
        mxx, wx = col_x(d["median"]), col_x(d["worst"])
        parts.append(text(504, y, name, size=12, weight="600", fill=INK))
        parts.append(text(504, y + 14, note, size=10.5, fill=col))
        parts.append(f'  <line x1="{mxx:.1f}" y1="{y}" x2="{wx:.1f}" y2="{y}" stroke="{col}" stroke-width="2" stroke-opacity="0.6"/>')
        parts.append(f'  <line x1="{wx:.1f}" y1="{y-5}" x2="{wx:.1f}" y2="{y+5}" stroke="{col}" stroke-width="2"/>')
        parts.append(f'  <circle cx="{mxx:.1f}" cy="{y}" r="6" fill="{col}"/>')
    parts.append(text(col_x(0.175), cy0 + 40, "0.175", size=10.5, weight="700", fill=INK, anchor="middle", mono=True))
    parts.append(text(col_x(0.76) + 2, cy0 + 40, "0.76", size=10.5, fill=MUTED, anchor="end", mono=True))
    parts.append(text(col_x(0.975) + 3, cy0 + 50, "0.975", size=10.5, weight="700", fill=INK, anchor="end", mono=True))
    parts.append(text(col_x(0.87) - 4, cy0 + 78, "0.87", size=10.5, fill=MUTED, mono=True))

    parts.append(text(504, cy1 + 38, "Partial collapse: ranks the copied pair first in 16 of 16 sets", size=11.5, fill=INK))

    # KPI strip: numbers over proportional hairline bars
    ky = py + 208
    parts.append(f'  <line x1="504" y1="{ky}" x2="912" y2="{ky}" stroke="{BORDER}"/>')
    for kx, title, full, stats, slot in (
        (504, "Clean sets left untouched", 100.0, SWEEP_RESTRAINT, 92),
        (712, "UI reskin alarms", 14.6, SWEEP_RESKIN, 70),
    ):
        parts.append(text(kx, ky + 21, title, size=12, weight="600", fill=INK))
        for i, (arm, val, label) in enumerate(stats):
            sx = kx + i * slot
            col = "#94A3B8" if i == 0 else EMERALD
            parts.append(text(sx, ky + 45, label, size=17, weight="700", fill=INK if i == 0 else EMERALD, mono=True))
            parts.append(f'  <rect x="{sx}" y="{ky+53}" width="{slot-14}" height="4" rx="2" fill="{PANEL_ALT}"/>')
            if val:
                parts.append(f'  <rect x="{sx}" y="{ky+53}" width="{val/full*(slot-14):.1f}" height="4" rx="2" fill="{col}"/>')
            parts.append(text(sx, ky + 73, arm, size=10.5, fill=MUTED))

    parts.append(text(32, 792, "Source: evals/REPORT.md §5 (Phases 2 and 3). Example audited live on jev-1.16.0 (0.98 → 0.06). reference-32 is author-built; closest calls sit near the gate.", size=10.5, fill=MUTED))
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# Figure 6: Type-2 collapse, blind OOD validation, and the pre-registered call
# ---------------------------------------------------------------------------
# OOD numbers: evals/results/type2_ood_latest.json. Dev AUCs: evals/REPORT.md section 5, Phase 4.
# Rows: signal, dev AUC (n=16), blind OOD AUC (n=24), outcome note, color.
TYPE2_AUC = [
    ("shared_framing", 0.945, 0.965, "held up", EMERALD),
    ("max_collision", 0.883, 0.924, "but 0/12 reach 0.805", SKY),
    ("mean(anchor)", 1.000, 0.753, "overfit dev, cut", ROSE),
    ("min(anchor)", 0.984, 0.642, "overfit dev, cut", ROSE),
]
TYPE2_CLICHE_SF = [0.38, 0.47, 0.70, 0.71, 0.72, 0.79, 0.83, 0.84, 0.89, 0.92, 0.93, 0.97]
TYPE2_DISTINCT_SF = [0.04, 0.06, 0.12, 0.13, 0.14, 0.15, 0.18, 0.19, 0.22, 0.46, 0.62, 0.63]
TYPE2_GATE = 0.85  # pre-registered
TYPE2_WARN = 0.70  # chosen after seeing OOD, so diagnostic only


def terrain_scene(
    x: float,
    cards: List[Tuple[str, ...]],
    wells: List[Tuple[float, float, float, int]],
    landings: List[float],
    empties: List[float],
    color: str,
    bowl: Tuple[float, float] | None = None,
) -> str:
    """`basin_scene` with a configurable landscape. All x values are offsets from `x`.

    wells: (center, depth, width, power); power 2 is a round basin, 6 a flat-bottomed bowl.
    landings[i]: where ball i drops. bowl: (left, right) span to tint as one shared framing.
    """
    card_y, card_h, card_w, rim, base, r = 146, 42, 82, 214.0, 298, 6.5
    card_x = [x + 41, x + 130, x + 219]

    def ground(gx: float) -> float:
        return rim + sum(dep * math.exp(-(abs((gx - x - c) / s) ** p)) for c, dep, s, p in wells)

    out: List[str] = []
    curve = " L".join(f"{gx:.1f},{ground(gx):.1f}" for gx in [x + i for i in range(261)])
    out.append(f'  <path d="M{curve} L{x+260:.1f},{base-8} Q{x+260:.1f},{base} {x+252:.1f},{base} L{x+8:.1f},{base} Q{x:.1f},{base} {x:.1f},{base-8} Z" fill="{PANEL_ALT}"/>')
    if bowl:
        b0, b1 = x + bowl[0], x + bowl[1]
        lid = max(ground(b0), ground(b1))
        span = [b0 + i for i in range(int(b1 - b0) + 1) if ground(b0 + i) >= lid]
        fill = " L".join(f"{gx:.1f},{ground(gx):.1f}" for gx in span)
        out.append(f'  <path d="M{fill} Z" fill="{color}" fill-opacity="0.2"/>')
        out.append(f'  <line x1="{span[0]:.1f}" y1="{lid:.1f}" x2="{span[-1]:.1f}" y2="{lid:.1f}" stroke="{color}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    out.append(f'  <path d="M{curve}" fill="none" stroke="{SUBTLE}" stroke-width="1.5"/>')

    # Drop each ball straight down until it touches the terrain or an earlier ball.
    balls: Dict[int, Tuple[float, float]] = {}
    for i in (0, 2, 1):
        bx, by = x + landings[i], rim - r
        while (
            min(math.hypot(k, by + 0.5 - ground(bx + k)) for k in range(-12, 13)) > r + 1.2
            and all(math.hypot(bx - qx, by + 0.5 - qy) > 2 * r + 1.5 for qx, qy in balls.values())
        ):
            by += 0.5
        balls[i] = (bx, by)

    for i, lines in enumerate(cards):
        cx, (bx, by) = card_x[i], balls[i]
        top = card_y + card_h
        out.append(f'  <path d="M{cx:.1f},{top} C{cx:.1f},{top+26} {bx:.1f},{top+8} {bx:.1f},{by-r:.1f}" fill="none" stroke="{color}" stroke-width="1.3" stroke-opacity="0.75"/>')
        out.append(f'  <rect x="{cx-card_w/2:.1f}" y="{card_y}" width="{card_w}" height="{card_h}" rx="7" fill="{BG}" stroke="{BORDER}"/>')
        for k, line in enumerate(lines):
            out.append(text(cx, card_y + card_h / 2 + 4 + (k - (len(lines) - 1) / 2) * 14, line, size=11, weight="600", fill=INK, anchor="middle"))
    for i in range(3):
        bx, by = balls[i]
        out.append(f'  <circle cx="{bx:.1f}" cy="{by:.1f}" r="{r}" fill="{color}"/>')
    for c in empties:
        out.append(text(x + c, ground(x + c) + 18, "empty", size=10, fill=MUTED, anchor="middle"))
    return "\n".join(out)


def beeswarm(values: List[float], step: float) -> List[Tuple[float, int]]:
    """Assign each value the smallest vertical lane (0, -1, 1, -2, ...) that avoids a neighbor within `step`."""
    placed: List[Tuple[float, int]] = []
    for v in sorted(values):
        lane = next(k for k in (0, -1, 1, -2, 2) if all(q != k or v - u >= step for u, q in placed))
        placed.append((v, lane))
    return placed


def build_fig6_type2_collapse() -> str:
    w, h = 960, 888
    parts: List[str] = []

    parts.append(text(32, 40, "ENTROPY SWEEP · TYPE-2 COLLAPSE", size=11, weight="700", fill=EMERALD, mono=True, letter_spacing="0.1em"))
    parts.append(text(32, 65, "Two Kinds of Mode Collapse, and the One That Slips Past Clone Checks", size=20, weight="700", fill=INK))
    parts.append(text(32, 87, "Comparing pairs catches copies. It takes one question about the whole set to catch options that all share the same assumption.", size=12.5, fill=MUTED))

    # ----- Top panel: three geometries ------------------------------------------
    parts.append(f'  <rect x="32" y="106" width="896" height="340" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    ax, mx, bx = 52, 350, 648
    parts.append(f'  <rect x="{mx-15}" y="113" width="290" height="326" rx="9" fill="{AMBER_DIM}" fill-opacity="0.32" stroke="{AMBER}" stroke-opacity="0.55"/>')

    three_basins = [(41, 40.0, 17.0, 2), (130, 66.0, 28.0, 2), (219, 40.0, 17.0, 2)]
    deep_basins = [(41, 62.0, 24.0, 2), (130, 62.0, 24.0, 2), (219, 62.0, 24.0, 2)]
    one_bowl = [(22, 58.0, 11.0, 2), (238, 58.0, 11.0, 2), (130, 25.0, 74.0, 8), (88, 9.0, 11.0, 2), (130, 9.0, 11.0, 2), (172, 9.0, 11.0, 2)]

    parts.append(text(ax, 132, "TYPE 1 · CLONES IN DISGUISE", size=11, weight="700", fill=ROSE, mono=True, letter_spacing="0.06em"))
    parts.append(terrain_scene(ax, [("Momentum",), ("Daily", "streak"), ("Habit", "chain")], three_basins, [122, 130, 138], [41, 219], ROSE))
    parts.append(text(ax + 130, 321, "Skip Tuesday. All three reset to zero.", size=11.5, weight="600", fill=INK, anchor="middle"))

    parts.append(text(mx, 132, "TYPE 2 · NEIGHBORING CLICHÉS", size=11, weight="700", fill=AMBER, mono=True, letter_spacing="0.06em"))
    parts.append(pill(mx + 222, 119, 38, 18, "NEW", bg=AMBER, stroke=AMBER, fg=BG, size=10))
    parts.append(terrain_scene(mx, [("Loading", "spinner"), ("Skeleton", "screen"), ("Progress", "bar")], one_bowl, [88, 130, 172], [22, 238], AMBER, bowl=(48, 212)))
    parts.append(text(mx + 130, 277, "one shared bowl: mask the wait", size=10.5, weight="600", fill="#FDE68A", anchor="middle"))
    parts.append(text(mx + 130, 321, "Still slow. Now with animation.", size=11.5, weight="600", fill=INK, anchor="middle"))

    parts.append(text(bx, 132, "REAL STRUCTURAL SPREAD", size=11, weight="700", fill=EMERALD, mono=True, letter_spacing="0.06em"))
    parts.append(terrain_scene(bx, [("Fix the", "query"), ("Skeleton", "screen"), ("Preload", "it")], deep_basins, [41, 130, 219], [], EMERALD))
    parts.append(text(bx + 130, 321, "Fix it, fake it, or start early.", size=11.5, weight="600", fill=INK, anchor="middle"))

    # Telemetry: the same three rows in every column, so values compare across
    rose = dict(bg=ROSE_DIM, stroke=ROSE, fg="#FECDD3", size=10.5)
    amber = dict(bg=AMBER_DIM, stroke=AMBER, fg="#FDE68A", size=10.5)
    green = dict(bg=EMERALD_DIM, stroke=EMERALD, fg="#CCFBF1", size=10.5)
    plain = dict(bg=BG, stroke=SUBTLE, fg=INK, size=10.5)
    r1, r2, r3, pw = 338, 366, 406, 142
    for cx in (ax, mx, bx):
        parts.append(f'  <line x1="{cx}" y1="{r3-9}" x2="{cx+260}" y2="{r3-9}" stroke="{BORDER if cx != mx else AMBER}" stroke-opacity="{1 if cx != mx else 0.35}"/>')

    parts.append(pill(ax, r1, pw, 22, "max_collision 0.98", **rose))
    parts.append(text(ax + pw + 10, r1 + 15, "over the 0.805 gate", size=11, fill=ROSE))
    parts.append(text(ax, r2 + 15, "Copies need only the pairwise check.", size=11, fill=MUTED))
    parts.append(pill(ax, r3, 64, 22, "EXPAND", **rose))
    parts.append(text(ax + 74, r3 + 15, "caught, sent back for new ideas", size=11, fill=INK))

    parts.append(pill(mx, r1, pw, 22, "max_collision 0.39", **plain))
    parts.append(text(mx + pw + 10, r1 + 15, "slips under 0.805", size=11, fill="#D9C9AE"))
    parts.append(pill(mx, r2, pw, 22, "shared_framing 0.99", **amber))
    parts.append(text(mx + pw + 10, r2 + 15, "caught, 1 question", size=11, weight="600", fill=AMBER))
    parts.append(pill(mx, r3, 50, 22, "STOP", **plain))
    parts.append(text(mx + 60, r3 + 15, "+", size=12, weight="600", fill="#D9C9AE", anchor="middle"))
    parts.append(pill(mx + 70, r3, 122, 22, "framing_warning", **amber))
    parts.append(text(mx + 202, r3 + 15, "flag only", size=11, fill="#D9C9AE"))

    parts.append(pill(bx, r1, pw, 22, "max_collision 0.04", **green))
    parts.append(text(bx + pw + 10, r1 + 15, "far under 0.805", size=11, fill=MUTED))
    parts.append(pill(bx, r2, pw, 22, "shared_framing 0.11", **green))
    parts.append(text(bx + pw + 10, r2 + 15, "three real levers", size=11, fill=MUTED))
    parts.append(pill(bx, r3, 50, 22, "STOP", **green))
    parts.append(text(bx + 60, r3 + 15, "zero edits", size=11, fill=INK))

    # ----- Bottom band ------------------------------------------------------------
    parts.append(text(32, 473, "WHY PRE-REGISTRATION MATTERS · DEV (16) → BLIND OOD (24)", size=11, weight="700", fill=SKY, mono=True, letter_spacing="0.1em"))
    py, ph = 486, 370

    # Left: slope chart, dev AUC to blind OOD AUC
    parts.append(f'  <rect x="32" y="{py}" width="440" height="{ph}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    parts.append(text(48, py + 26, "The best scores on our own cases fell apart on blind ones", size=13.5, weight="700", fill=INK))
    parts.append(text(48, py + 44, "AUC at telling Type-2 sets from distinct sets", size=11, fill=MUTED))
    sx0, sx1, sy0, sy1 = 196, 318, py + 104, py + 304

    def auc_y(v: float) -> float:
        return sy1 - (v - 0.5) / 0.5 * (sy1 - sy0)

    parts.append(f'  <rect x="{sx0}" y="{auc_y(1.0):.1f}" width="{sx1-sx0}" height="{auc_y(0.9)-auc_y(1.0):.1f}" fill="{EMERALD}" fill-opacity="0.1"/>')
    for tick, label in ((0.75, "0.75"), (0.5, "0.50 coin flip")):
        parts.append(f'  <line x1="{sx0}" y1="{auc_y(tick):.1f}" x2="{sx1}" y2="{auc_y(tick):.1f}" stroke="{BORDER}"/>')
        parts.append(text(sx0 - 12, auc_y(tick) + 4, label, size=10.5, fill=MUTED, anchor="end", mono=True))
    for sx, head, sub in ((sx0, "DEV · 16", "we wrote these"), (sx1, "BLIND OOD · 24", "two other models")):
        parts.append(f'  <line x1="{sx}" y1="{sy0-6}" x2="{sx}" y2="{sy1}" stroke="{SUBTLE}"/>')
        parts.append(text(sx, py + 74, head, size=10.5, weight="700", fill=INK, anchor="middle", mono=True))
        parts.append(text(sx, py + 88, sub, size=10.5, fill=MUTED, anchor="middle"))

    dev_nudge = {"mean(anchor)": -4, "min(anchor)": 4, "shared_framing": 3}  # px, keeps 14px between labels
    for name, dev, ood, note, col in reversed(TYPE2_AUC):
        y0, y1, win = auc_y(dev), auc_y(ood), name == "shared_framing"
        parts.append(f'  <line x1="{sx0}" y1="{y0:.1f}" x2="{sx1}" y2="{y1:.1f}" stroke="{col}" stroke-width="{3.5 if win else 2}"/>')
        for px, vy in ((sx0, y0), (sx1, y1)):
            parts.append(f'  <circle cx="{px}" cy="{vy:.1f}" r="{5.5 if win else 4.5}" fill="{col}" stroke="{PANEL}" stroke-width="1.5"/>')
        parts.append(text(sx0 - 12, y0 + 4 + dev_nudge.get(name, 0), f"{name} {dev:.3f}", size=10.5, weight="700" if win else "400", fill=col if win else INK, anchor="end", mono=True))
        parts.append(text(sx1 + 12, y1 + 5, f"{ood:.3f}", size=14, weight="700", fill=col, mono=True))
        parts.append(text(sx1 + 62, y1 + 5, f"{ood-dev:+.3f}".replace("-", "−"), size=10.5, fill=MUTED, mono=True))
        parts.append(text(sx1 + 12, y1 + (-11 if win else 20), note, size=11, weight="600" if win else "400", fill=col if win else INK))
    parts.append(f'  <rect x="48" y="{py+323}" width="10" height="10" rx="2" fill="{EMERALD}" fill-opacity="0.25"/>')
    parts.append(text(64, py + 332, "Pre-registered bar: AUC ≥ 0.90", size=11, fill=MUTED))
    parts.append(text(48, py + 352, "Why anchors failed: good textbook sets look like clichés too.", size=11.5, fill=INK))

    # Right: every blind set, one dot each
    parts.append(f'  <rect x="488" y="{py}" width="440" height="{ph}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
    parts.append(text(504, py + 26, "The signal is real, but our frozen gate missed its bar", size=13.5, weight="700", fill=INK))
    parts.append(text(504, py + 44, "shared_framing per blind set: one dot each, 12 + 12", size=11, fill=MUTED))
    c0, cw, cy0, cy1 = 610, 296, py + 78, py + 194

    def sf_x(v: float) -> float:
        return c0 + v * cw

    gate, warn, neg_max = sf_x(TYPE2_GATE), sf_x(TYPE2_WARN), sf_x(max(TYPE2_DISTINCT_SF))
    parts.append(f'  <rect x="{c0}" y="{cy0}" width="{cw}" height="{cy1-cy0}" fill="{PANEL_ALT}" fill-opacity="0.7"/>')
    parts.append(f'  <rect x="{neg_max:.1f}" y="{cy0}" width="{warn-neg_max:.1f}" height="{cy1-cy0}" fill="{AMBER}" fill-opacity="0.2"/>')
    parts.append(f'  <line x1="{warn:.1f}" y1="{cy0}" x2="{warn:.1f}" y2="{cy1}" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    parts.append(f'  <line x1="{gate:.1f}" y1="{cy0-5}" x2="{gate:.1f}" y2="{cy1}" stroke="{INK}" stroke-width="1.5"/>')
    parts.append(text(912, cy0 - 10, "0.85 pre-registered", size=10.5, weight="700", fill=INK, anchor="end", mono=True))
    for tick in (0.0, 0.5, 1.0):
        parts.append(text(sf_x(tick), cy1 + 15, f"{tick:.1f}", size=10.5, fill=MUTED, anchor="middle", mono=True))
    parts.append(text((neg_max + warn) / 2, cy1 + 15, "gap", size=10.5, weight="700", fill=AMBER, anchor="middle"))

    dr = 4.3
    for cy, name, note, vals, col in (
        (cy0 + 30, "Type-2 clichés", "10/12 at ≥ 0.70", TYPE2_CLICHE_SF, AMBER),
        (cy0 + 78, "Distinct sets", "12/12 at ≤ 0.63", TYPE2_DISTINCT_SF, EMERALD),
    ):
        parts.append(text(504, cy, name, size=12, weight="600", fill=INK))
        parts.append(text(504, cy + 14, note, size=10.5, fill=col))
        for v, lane in beeswarm(vals, 2 * dr / cw):
            parts.append(f'  <circle cx="{sf_x(v):.1f}" cy="{cy + lane * 2 * dr:.1f}" r="{dr}" fill="{col}" stroke="{PANEL}" stroke-width="0.8"/>')
    parts.append(text(sf_x(0.165), cy0 + 107, "median 0.165", size=10.5, fill=MUTED, anchor="middle"))
    parts.append(text(neg_max - 5, cy0 + 107, "closest 0.63", size=10.5, fill=MUTED, anchor="end"))

    for ty, val, col, head, sub in (
        (py + 232, "0.85", INK, "Set in advance: 4/12 caught, bar was 75%", "0/12 false alarms, but too few caught to override STOP"),
        (py + 268, "0.70", AMBER, "Seen afterward: 10/12 caught, 0/12 false alarms", "Fit to these 24 sets, so it ships as a warning only"),
    ):
        parts.append(text(504, ty + 5, val, size=15, weight="700", fill=col, mono=True))
        parts.append(text(552, ty, head, size=11.5, weight="600", fill=INK))
        parts.append(text(552, ty + 15, sub, size=11, fill=MUTED))

    ky = py + 296
    parts.append(f'  <line x1="504" y1="{ky}" x2="912" y2="{ky}" stroke="{BORDER}"/>')
    for kx, val, l1, l2 in (
        (504, "0 / 12", "false alarms, incl. 11", "hard textbook controls"),
        (648, "$0", "extra cost: 1 boolean", "in the same Jev call"),
        (788, "Diagnostic", "non-gating until the", "next OOD check"),
    ):
        parts.append(text(kx, ky + 26, val, size=17, weight="700", fill=EMERALD, mono=True))
        parts.append(text(kx, ky + 44, l1, size=10.5, fill=MUTED))
        parts.append(text(kx, ky + 58, l2, size=10.5, fill=MUTED))

    parts.append(text(32, 875, "Source: evals/datasets/entropy_sweep_type2_ood.json & evals/results/type2_ood_latest.json (jev-1.16.0). 24 blind OOD cases by Opus 5.6 + GPT-6.3 Astra. Dev: REPORT.md §5.", size=10.5, fill=MUTED))
    return svg_wrap(w, h, "\n".join(parts))


# ===== END drop-in ==========================================================


def main(argv: List[str]) -> int:
    """Regenerate every figure, or only those whose filename starts with a given prefix (e.g. `05`)."""
    OUT.mkdir(parents=True, exist_ok=True)
    figs = {
        "01-mental-model.svg": build_fig1_mental_model,
        "02-trigger-geometry.svg": build_fig2_trigger_geometry,
        "04-ui-craft-calibration.svg": build_fig4_ui_craft,
        "05-entropy-sweep.svg": build_fig5_entropy_sweep,
        "06-type2-collapse.svg": build_fig6_type2_collapse,
    }
    selected = {f: b for f, b in figs.items() if not argv or f.startswith(tuple(argv))}
    if not selected:
        print(f"no figure matches {argv}; choose from {', '.join(figs)}", file=sys.stderr)
        return 2
    for fname, build in selected.items():
        content = build()
        p = OUT / fname
        p.write_text(content, encoding="utf-8")
        print(f"wrote {p.relative_to(ROOT)} ({len(content):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
