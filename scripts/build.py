#!/usr/bin/env python3
"""Single-source-of-truth static site generator.
Reads data/*.json and writes:
  - index.html (Home + Story Deck + Know More panels, readable without JS)
  - details/index.html (plain scrolling Details page with jump links)
  - projects/index.html + projects/<slug>/index.html (legacy project URLs)
  - llms.txt, llms-full.txt, sitemap.xml

Standard library only. Run: python3 scripts/build.py
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PROJECTS_DIR = ROOT / "projects"
DETAILS_DIR = ROOT / "details"

PLUS_ICON = (
    '<svg class="call-icon" viewBox="0 0 16 16" aria-hidden="true">'
    '<path d="M8 2.5v11M2.5 8h11" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/>'
    "</svg>"
)
ARROW_LEFT_ICON = (
    '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">'
    '<path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" stroke-linejoin="miter"/>'
    "</svg>"
)
ARROW_RIGHT_ICON = (
    '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">'
    '<path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" stroke-linejoin="miter"/>'
    "</svg>"
)
CLOSE_ICON = (
    '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">'
    '<path d="M3 3l10 10M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/>'
    "</svg>"
)
EXT_ICON = (
    '<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true">'
    '<path d="M5 3h8v8M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/>'
    "</svg>"
)


def load_json(name: str) -> dict:
    with (DATA_DIR / name).open("r", encoding="utf-8") as fh:
        return json.load(fh)


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def safe_url(url: str | None) -> str:
    if not url or not isinstance(url, str):
        return ""
    trimmed = url.strip()
    if trimmed.startswith(("https://", "http://", "mailto:", "./", "../", "#")):
        return trimmed
    return ""


def root_rel(path: str, prefix: str) -> str:
    clean = path.strip()
    if clean.startswith("./"):
        return prefix + clean[2:]
    return clean


def is_raster(src: str | None) -> bool:
    return bool(src and re.search(r"\.(jpe?g|png|webp)$", src, re.I))


def person_json_ld(data: dict) -> dict:
    profile = data["profile"]
    exp_by_id = {e["id"]: e for e in data["experience"].get("items", [])}
    gr = exp_by_id.get("exp-00", {})
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    same_as = [
        u for u in [
            profile.get("website", {}).get("url"),
            profile.get("github", {}).get("url"),
            "https://secondchancedei.wixsite.com/secondchance",
        ] if u
    ]
    awards = [
        f"{a['title']} — {a.get('issuer', '')}".strip(" —")
        for a in data["achievements"].get("items", [])
        if a.get("category") == "Academic Honor"
    ] + [
        f"{c.get('placement', '')} — {c.get('name', '')}, {c.get('organizer', '')}".strip(" —,")
        for c in data["competitions"].get("items", [])
    ]
    return {
        "@type": "Person",
        "@id": site_url + "#person",
        "name": profile.get("displayName", ""),
        "alternateName": profile.get("username", ""),
        "url": site_url,
        "image": site_url + "assets/images/profile-photo.jpg",
        "jobTitle": gr.get("role", "Product Intern"),
        "description": profile.get("summary", ""),
        "email": f"mailto:{profile['email']}",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Greater Agra Area",
            "addressRegion": "Uttar Pradesh",
            "addressCountry": "IN",
        },
        "worksFor": {
            "@type": "Organization",
            "name": "GradRight Inc.",
            "url": "https://www.linkedin.com/company/gradright/",
        },
        "hasOccupation": {
            "@type": "Occupation",
            "name": gr.get("role", "Product Intern"),
            "description": gr.get("headline", ""),
        },
        "alumniOf": {
            "@type": "CollegeOrUniversity",
            "name": "Dayalbagh Educational Institute (D.E.I.), Agra",
        },
        "sameAs": same_as,
        "award": awards,
    }


def render_link_btn(label: str, url: str, external: bool = True, cls: str = "btn btn-outline") -> str:
    href = safe_url(url)
    if not href:
        return ""
    attrs = ' target="_blank" rel="noopener noreferrer"' if external else ""
    icon = EXT_ICON if external else ""
    return f'<a class="{cls}" href="{esc(href)}"{attrs}>{esc(label)}{icon}</a>'


def render_footer(profile: dict, prefix: str) -> str:
    year = (profile.get("lastUpdated") or "2026")[:4]
    linkedin = safe_url(profile.get("website", {}).get("url"))
    github = safe_url(profile.get("github", {}).get("url"))
    links = [
        f'<a href="{prefix}index.html">Home</a>',
        f'<a href="{prefix}details/">Details</a>',
        f'<a href="{prefix}projects/">Projects</a>',
        f'<a href="{prefix}llms.txt">llms.txt</a>',
        f'<a href="{prefix}llms-full.txt">llms-full.txt</a>',
        f'<a href="{prefix}sitemap.xml">Sitemap</a>',
    ]
    if linkedin:
        links.append(f'<a href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">LinkedIn</a>')
    if github:
        links.append(f'<a href="{esc(github)}" target="_blank" rel="noopener noreferrer">GitHub</a>')
    return (
        '<footer class="doc-footer">'
        f'<div class="doc-footer-links">{"".join(links)}</div>'
        f'<p class="footer-copy">© {esc(year)} {esc(profile.get("displayName", ""))}</p>'
        "</footer>"
    )


def render_panel_stats(stats: list[tuple[str, str]]) -> str:
    items = "".join(
        f'<div class="panel-stat">'
        f'<span class="panel-stat-value">{esc(val)}</span>'
        f'<span class="panel-stat-label">{esc(lbl)}</span>'
        f"</div>"
        for val, lbl in stats
    )
    return f'<div class="panel-stats">{items}</div>'


def render_narrative(rows: list[tuple[str, str]]) -> str:
    items = "".join(
        f'<div class="narrative-item"><h4>{esc(h)}</h4><p>{esc(t)}</p></div>'
        for h, t in rows if t
    )
    return f'<div class="panel-narrative">{items}</div>'


def render_meta_rows(rows: list[tuple[str, str]]) -> str:
    items = "".join(
        f'<div class="meta-row"><span class="meta-label">{esc(k)}</span><span class="meta-val">{esc(v)}</span></div>'
        for k, v in rows if v
    )
    return f'<div class="panel-meta">{items}</div>' if items else ""


# ---------------------------------------------------------------------------
# Phase A interactive panel visuals (inline SVG + accessible HTML controls)
# ---------------------------------------------------------------------------

def render_who_timeline(exp_by_id: dict) -> str:
    nn = exp_by_id["exp-02"]
    pl = exp_by_id["exp-01"]
    gr = exp_by_id["exp-00"]
    cp = exp_by_id["exp-00b"]

    tl_items = {
        "samvedna": {
            "label": "Samvedna",
            "line1": f"Samvedna / Nagar Nigam · {nn['startDate']} – {nn['endDate']}",
            "line2": f"{nn['role']} ({nn['type'].split(' · ')[-1]}). Tracked bulk waste generator compliance in the field.",
        },
        "plantables": {
            "label": "Plantables",
            "line1": f"Plantables · {pl['startDate']} – {pl['endDate']}",
            "line2": f"{pl['role']}, {pl['location'].split(',')[0]}. {pl['headline']}.",
        },
        "gradright": {
            "label": "GradRight",
            "line1": f"GradRight · {gr['startDate']} – now",
            "line2": f"{gr['role']}, {gr['location']}. {gr['headline']}.",
        },
        "curiouspi": {
            "label": "CuriousPi",
            "line1": f"CuriousPi · {cp['startDate']}, paused (not counted in ~20 mo)",
            "line2": f"{cp['role']}. {cp['headline']}.",
        },
    }

    # Axis: Jun 2024 (month 0) to Dec 2026 (month 30) across x=8..312 (w=304)
    def mx(month: float) -> float:
        return round(8.0 + (month / 30.0) * 304.0, 1)

    x_nn, w_nn = mx(0), round(mx(2) - mx(0), 1)          # Jun–Aug 2024 (2 mo)
    x_pl, w_pl = mx(2), round(mx(14) - mx(2), 1)         # Aug 2024–Aug 2025 (12 mo)
    x_gr, w_gr = mx(24), round(mx(30) - mx(24), 1)       # Jun 2026–now (6 mo)
    x_cp = mx(15)                                        # Sep 2025 (paused)
    x_2025 = mx(7)
    x_2026 = mx(19)

    json_payload = html.escape(json.dumps(tl_items, ensure_ascii=False), quote=False)
    buttons = "".join(
        f'<button type="button" class="chip-btn" data-tl-id="{esc(k)}" '
        f'aria-pressed="{"true" if k == "gradright" else "false"}">{esc(v["label"])}</button>'
        for k, v in tl_items.items()
    )
    equiv_li = "".join(
        f'<li><strong>{esc(v["line1"])}:</strong> {esc(v["line2"])}</li>'
        for v in tl_items.values()
    )

    return f"""<div class="panel-visual-box" data-widget="timeline">
  <p class="visual-heading">Experience timeline (to scale, Jun 2024 – Dec 2026)</p>
  <svg class="visual-svg" viewBox="0 0 320 138" role="group" aria-label="Experience timeline to scale from June 2024 to December 2026">
    <text x="8" y="14" font-size="11" fill="#5C6370" font-family="Inter, sans-serif">Counted in ~20 months</text>
    <line x1="8" y1="36" x2="312" y2="36" stroke="#E3E4E8" stroke-width="1"/>

    <g class="tl-seg" role="button" tabindex="0" data-tl-id="samvedna" data-tl-kind="work" aria-pressed="false" aria-label="Samvedna and Nagar Nigam, June to August 2024">
      <rect class="tl-seg-bar" x="{x_nn}" y="24" width="{w_nn}" height="24" fill="#5C6370" stroke="#FAFAF8" stroke-width="1"/>
    </g>
    <g class="tl-seg" role="button" tabindex="0" data-tl-id="plantables" data-tl-kind="work" aria-pressed="false" aria-label="Plantables, August 2024 to August 2025">
      <rect class="tl-seg-bar" x="{x_pl}" y="24" width="{w_pl}" height="24" fill="#5C6370" stroke="#FAFAF8" stroke-width="1"/>
      <text x="{round(x_pl + w_pl / 2, 1)}" y="40" text-anchor="middle" font-size="11" font-weight="500" fill="#FFFFFF" font-family="Inter, sans-serif">Plantables</text>
    </g>
    <g class="tl-seg" role="button" tabindex="0" data-tl-id="gradright" data-tl-kind="work" aria-pressed="true" aria-label="GradRight, June 2026 to now">
      <rect class="tl-seg-bar" x="{x_gr}" y="24" width="{w_gr}" height="24" fill="#14161A" stroke="#14161A" stroke-width="1"/>
      <text x="{round(x_gr + w_gr / 2, 1)}" y="40" text-anchor="middle" font-size="10.5" font-weight="500" fill="#FFFFFF" font-family="Inter, sans-serif">GradRight</text>
    </g>

    <text x="8" y="68" font-size="11" fill="#5C6370" font-family="Inter, sans-serif">MBA dissertation project (not counted)</text>
    <line x1="8" y1="88" x2="312" y2="88" stroke="#E3E4E8" stroke-width="1"/>
    <g class="tl-seg" role="button" tabindex="0" data-tl-id="curiouspi" data-tl-kind="paused" aria-pressed="false" aria-label="CuriousPi, September 2025, paused">
      <rect class="tl-seg-bar" x="{x_cp}" y="77" width="18" height="22" fill="#FFFFFF" stroke="#8A5A00" stroke-width="1.5" stroke-dasharray="3 2"/>
      <text x="{round(x_cp - 6, 1)}" y="92" text-anchor="end" font-size="10.5" fill="#5C6370" font-family="Inter, sans-serif">CuriousPi · Sep '25 (paused)</text>
    </g>

    <line x1="8" y1="112" x2="312" y2="112" stroke="#E3E4E8" stroke-width="1"/>
    <line x1="8" y1="108" x2="8" y2="116" stroke="#5C6370" stroke-width="1"/>
    <line x1="{x_2025}" y1="108" x2="{x_2025}" y2="116" stroke="#5C6370" stroke-width="1"/>
    <line x1="{x_2026}" y1="108" x2="{x_2026}" y2="116" stroke="#5C6370" stroke-width="1"/>
    <line x1="312" y1="108" x2="312" y2="116" stroke="#5C6370" stroke-width="1"/>
    <text x="8" y="130" font-size="11" fill="#5C6370" font-family="Inter, sans-serif">Jun '24</text>
    <text x="{x_2025}" y="130" text-anchor="middle" font-size="11" fill="#5C6370" font-family="Inter, sans-serif">2025</text>
    <text x="{x_2026}" y="130" text-anchor="middle" font-size="11" fill="#5C6370" font-family="Inter, sans-serif">2026</text>
    <text x="312" y="130" text-anchor="end" font-size="11" fill="#5C6370" font-family="Inter, sans-serif">Dec '26</text>
  </svg>
  <div class="tl-buttons" role="group" aria-label="Select timeline segment">{buttons}</div>
  <div class="visual-readout js-tl-readout" aria-live="polite">
    <p><strong>{esc(tl_items["gradright"]["line1"])}</strong></p>
    <p>{esc(tl_items["gradright"]["line2"])}</p>
  </div>
  <ul class="text-equiv js-sr-equiv">{equiv_li}</ul>
  <script type="application/json" class="js-tl-data">{json_payload}</script>
</div>"""


def render_stepper_widget(heading: str, steps: list[dict], accent_hex: str, aria_label: str) -> str:
    # 4 horizontal nodes across x=32, 117, 203, 288 in viewBox 320x52
    xs = [32, 117, 203, 288]
    lines_svg = "".join(
        f'<line data-step-line="{i}" x1="{xs[i]}" y1="20" x2="{xs[i+1]}" y2="20" '
        f'stroke="#E3E4E8" stroke-width="2"/>'
        for i in range(len(steps) - 1)
    )
    nodes_svg = "".join(
        f'<g data-step-node="{i}">'
        f'<rect x="{xs[i]-12}" y="8" width="24" height="24" fill="{accent_hex if i == 0 else "#FFFFFF"}" '
        f'stroke="{accent_hex if i == 0 else "#E3E4E8"}" stroke-width="{"2" if i == 0 else "1.5"}"/>'
        f'<text class="svg-step-num" x="{xs[i]}" y="24" text-anchor="middle" font-size="11.5" font-weight="600" '
        f'fill="{"#FFFFFF" if i == 0 else "#5C6370"}" font-family="Inter, sans-serif">{i+1}</text>'
        f'<text x="{xs[i]}" y="46" text-anchor="middle" font-size="10.5" fill="#5C6370" font-family="Inter, sans-serif">{esc(s["label"])}</text>'
        f"</g>"
        for i, s in enumerate(steps)
    )
    btns = "".join(
        f'<button type="button" class="step-btn" role="tab" aria-selected="{"true" if i == 0 else "false"}" '
        f'tabindex="{"0" if i == 0 else "-1"}">{esc(s["label"])}</button>'
        for i, s in enumerate(steps)
    )
    equiv_li = "".join(
        f'<li><strong>{esc(s["label"])}:</strong> {esc(s["text"])}</li>'
        for s in steps
    )
    json_payload = html.escape(json.dumps(steps, ensure_ascii=False), quote=False)
    return f"""<div class="panel-visual-box" data-widget="stepper" data-accent-hex="{esc(accent_hex)}">
  <p class="visual-heading">{esc(heading)}</p>
  <svg class="visual-svg" viewBox="0 0 320 52" aria-hidden="true">
    {lines_svg}
    {nodes_svg}
  </svg>
  <div class="stepper-controls" role="tablist" aria-label="{esc(aria_label)}">{btns}</div>
  <div class="step-panel js-step-panel" aria-live="polite">
    <p><strong>{esc(steps[0]["label"])}: </strong>{esc(steps[0]["text"])}</p>
  </div>
  <ol class="text-equiv js-sr-equiv">{equiv_li}</ol>
  <script type="application/json" class="js-stepper-data">{json_payload}</script>
</div>"""


def render_chess_visual() -> str:
    modes = {
        "nokey": {
            "nodeTitle": "Rule-based",
            "nodeSub": "Works offline",
            "rows": [
                {"label": "Before testing", "text": "Nothing useful shown without a key."},
                {"label": "Now", "text": "Rule-based explanations run on the phone — moves labelled Best to Blunder, accuracy scores, evaluation graph, PGN import and replay."},
            ],
        },
        "key": {
            "nodeTitle": "Gemini AI",
            "nodeSub": "Deeper coaching",
            "rows": [
                {"label": "With key", "text": "Deeper AI coaching on top of Stockfish's evaluation, using your own Gemini key so the app stays free."},
                {"label": "Data note", "text": "Engine analysis is offline on the phone; AI coaching calls the Gemini API."},
            ],
        },
    }
    json_payload = html.escape(json.dumps(modes, ensure_ascii=False), quote=False)
    return f"""<div class="panel-visual-box" data-widget="chess-switch">
  <p class="visual-heading">How explanations work</p>
  <div class="mode-switch" role="group" aria-label="Explanation mode">
    <button type="button" class="mode-btn" data-mode="nokey" aria-pressed="true">Without API key</button>
    <button type="button" class="mode-btn" data-mode="key" aria-pressed="false">With key</button>
  </div>
  <svg class="visual-svg" viewBox="0 0 320 76" role="img" aria-label="Chess Lens flow from PGN game to Stockfish 16 on phone to explanation layer">
    <rect x="2" y="14" width="88" height="48" fill="#FFFFFF" stroke="#E3E4E8" stroke-width="1.5"/>
    <text x="46" y="34" text-anchor="middle" font-size="11" font-weight="600" fill="#14161A" font-family="Inter, sans-serif">PGN game</text>
    <text x="46" y="50" text-anchor="middle" font-size="9.5" fill="#5C6370" font-family="Inter, sans-serif">Import / replay</text>

    <line x1="90" y1="38" x2="108" y2="38" stroke="#00796B" stroke-width="1.8"/>
    <path d="M103 33 L109 38 L103 43" fill="none" stroke="#00796B" stroke-width="1.8"/>

    <rect x="111" y="14" width="92" height="48" fill="#FFFFFF" stroke="#00796B" stroke-width="1.5"/>
    <text x="157" y="34" text-anchor="middle" font-size="11" font-weight="600" fill="#14161A" font-family="Inter, sans-serif">Stockfish 16</text>
    <text x="157" y="50" text-anchor="middle" font-size="9.5" fill="#5C6370" font-family="Inter, sans-serif">Runs on phone</text>

    <line x1="203" y1="38" x2="221" y2="38" stroke="#00796B" stroke-width="1.8"/>
    <path d="M216 33 L222 38 L216 43" fill="none" stroke="#00796B" stroke-width="1.8"/>

    <rect class="js-chess-node" x="224" y="14" width="94" height="48" fill="#FFFFFF" stroke="#00796B" stroke-width="1.8"/>
    <text class="js-chess-node-title" x="271" y="34" text-anchor="middle" font-size="11" font-weight="600" fill="#14161A" font-family="Inter, sans-serif">Rule-based</text>
    <text class="js-chess-node-sub" x="271" y="50" text-anchor="middle" font-size="9.5" fill="#5C6370" font-family="Inter, sans-serif">Works offline</text>
  </svg>
  <div class="mode-detail-list js-chess-detail" aria-live="polite">
    <div class="mode-detail-row"><strong>Before testing: </strong><span>Nothing useful shown without a key.</span></div>
    <div class="mode-detail-row"><strong>Now: </strong><span>Rule-based explanations run on the phone — moves labelled Best to Blunder, accuracy scores, evaluation graph, PGN import and replay.</span></div>
  </div>
  <ul class="text-equiv js-sr-equiv">
    <li><strong>Without API key:</strong> Before testing, nothing useful was shown. Now, rule-based explanations run offline on the phone.</li>
    <li><strong>With key:</strong> Adds deeper AI coaching using your own Gemini key. Game data is sent to the Gemini API when using AI coaching.</li>
  </ul>
  <script type="application/json" class="js-chess-data">{json_payload}</script>
</div>"""


def render_chess_calls() -> str:
    calls = [
        ("Stockfish calculates, AI explains", "AI only explains, so advice stays grounded."),
        ("Runs on phone", "Analysis runs offline on the phone, with no server for me to run."),
        ("Time not depth", "Time per move instead of depth — easier to understand, and faster to control."),
        ("Bring your own key", "Users bring their own Gemini key, so the app stays free."),
        ("Cut history, puzzles, iOS", "Given up to ship v1. The app is about 140 MB because Stockfish's neural network is bundled."),
    ]
    rows = "".join(
        f'<details class="call-row"><summary><span>{esc(title)}</span>{PLUS_ICON}</summary>'
        f'<p class="call-answer">{esc(detail)}</p></details>'
        for title, detail in calls
    )
    return f'<div class="calls-section"><p class="calls-heading">Calls I made</p>{rows}</div>'


# ---------------------------------------------------------------------------
# Phase B interactive panel visuals (inline SVG + accessible HTML controls)
# ---------------------------------------------------------------------------

def render_plantables_visual() -> str:
    modes = {
        "count": {
            "label": "Judged by count (example)",
            "text": "When judged by count alone, 1,000 paper cuts overshadow 100 precise cuts, so careful work goes unnoticed.",
        },
        "effort": {
            "label": "Judged by effort (example)",
            "text": "Precision and effort now count, combined with manager and team lead scores. No weights or scores are shown here.",
        },
    }
    json_payload = html.escape(json.dumps(modes, ensure_ascii=False), quote=False)
    return f"""<div class="panel-visual-box" data-widget="plantables-switch">
  <p class="visual-heading">How work is judged</p>
  <p class="visual-label-note">Example only — no weights or scores shown.</p>
  <div class="mode-switch" role="group" aria-label="Scoring view">
    <button type="button" class="mode-btn" data-pl-mode="count" aria-pressed="true">Judged by count</button>
    <button type="button" class="mode-btn" data-pl-mode="effort" aria-pressed="false">Judged by effort</button>
  </div>
  <svg class="visual-svg" viewBox="0 0 320 98" role="img" aria-label="Example comparing Worker A with 1,000 paper cuts and Worker B with 100 precise cuts">
    <g class="js-pl-count">
      <text x="2" y="18" font-size="11" font-weight="600" fill="#14161A" font-family="Inter, sans-serif">Worker A · 1,000 paper cuts</text>
      <rect x="2" y="25" width="290" height="18" fill="#6A3FC4"/>
      <text x="2" y="64" font-size="11" font-weight="600" fill="#14161A" font-family="Inter, sans-serif">Worker B · 100 precise cuts</text>
      <rect x="2" y="71" width="29" height="18" fill="#6A3FC4"/>
    </g>
    <g class="js-pl-effort" style="display:none">
      <text x="2" y="18" font-size="11" font-weight="600" fill="#14161A" font-family="Inter, sans-serif">Worker A · 1,000 paper cuts</text>
      <rect x="2" y="25" width="96" height="18" fill="#FFFFFF" stroke="#6A3FC4" stroke-width="1.5"/>
      <text x="50" y="37" text-anchor="middle" font-size="9.5" fill="#14161A" font-family="Inter, sans-serif">Effort</text>
      <rect x="102" y="25" width="96" height="18" fill="#FFFFFF" stroke="#6A3FC4" stroke-width="1.5"/>
      <text x="150" y="37" text-anchor="middle" font-size="9.5" fill="#14161A" font-family="Inter, sans-serif">Manager score</text>
      <rect x="202" y="25" width="106" height="18" fill="#FFFFFF" stroke="#6A3FC4" stroke-width="1.5"/>
      <text x="255" y="37" text-anchor="middle" font-size="9.5" fill="#14161A" font-family="Inter, sans-serif">Team lead score</text>

      <text x="2" y="64" font-size="11" font-weight="600" fill="#14161A" font-family="Inter, sans-serif">Worker B · 100 precise cuts</text>
      <rect x="2" y="71" width="96" height="18" fill="#6A3FC4" stroke="#6A3FC4" stroke-width="1.5"/>
      <text x="50" y="83" text-anchor="middle" font-size="9.5" fill="#FFFFFF" font-family="Inter, sans-serif">Precision + effort</text>
      <rect x="102" y="71" width="96" height="18" fill="#FFFFFF" stroke="#6A3FC4" stroke-width="1.5"/>
      <text x="150" y="83" text-anchor="middle" font-size="9.5" fill="#14161A" font-family="Inter, sans-serif">Manager score</text>
      <rect x="202" y="71" width="106" height="18" fill="#FFFFFF" stroke="#6A3FC4" stroke-width="1.5"/>
      <text x="255" y="83" text-anchor="middle" font-size="9.5" fill="#14161A" font-family="Inter, sans-serif">Team lead score</text>
    </g>
  </svg>
  <div class="visual-readout js-pl-readout" aria-live="polite">
    <p><strong>{esc(modes["count"]["label"])}: </strong>{esc(modes["count"]["text"])}</p>
  </div>
  <ul class="text-equiv js-sr-equiv">
    <li><strong>Judged by count (example):</strong> {esc(modes["count"]["text"])}</li>
    <li><strong>Judged by effort (example):</strong> {esc(modes["effort"]["text"])}</li>
  </ul>
  <script type="application/json" class="js-pl-data">{json_payload}</script>
</div>"""


def render_compost_visual() -> str:
    cfg = {
        "stages": {
            "mesophilic": {
                "label": "Mesophilic",
                "text": "Early stage as microbes start breaking down waste and the pile begins warming.",
            },
            "thermophilic": {
                "label": "Thermophilic",
                "text": "High-heat active phase showing real microbial decomposition inside the pile.",
            },
            "cooling": {
                "label": "Cooling",
                "text": "Temperature drops back toward ambient as rapid breakdown slows.",
            },
            "maturation": {
                "label": "Maturation",
                "text": "Final curing stage where temperature settles and compost stabilises.",
            },
        },
        "flat": "A flat line near ambient with no heat rise signals little or no active composting.",
    }
    json_payload = html.escape(json.dumps(cfg, ensure_ascii=False), quote=False)
    stage_btns = "".join(
        f'<button type="button" class="chip-btn" data-cp-stage="{k}" '
        f'aria-pressed="{"true" if k == "thermophilic" else "false"}">{esc(v["label"])}</button>'
        for k, v in cfg["stages"].items()
    )
    equiv_li = "".join(
        f'<li><strong>{esc(v["label"])}:</strong> {esc(v["text"])}</li>'
        for v in cfg["stages"].values()
    ) + f'<li><strong>No composting:</strong> {esc(cfg["flat"])}</li>'

    return f"""<div class="panel-visual-box" data-widget="compost-chart">
  <p class="visual-heading">Composting temperature pattern</p>
  <p class="visual-label-note">Illustration, not measured data</p>
  <div class="mode-switch" role="group" aria-label="Composting pattern view">
    <button type="button" class="mode-btn" data-cp-mode="active" aria-pressed="true">Active composting</button>
    <button type="button" class="mode-btn" data-cp-mode="flat" aria-pressed="false">No composting</button>
  </div>
  <svg class="visual-svg" viewBox="0 0 320 126" role="img" aria-label="Illustrative composting temperature curve across mesophilic, thermophilic, cooling, and maturation stages compared with a flat no-composting line">
    <line x1="28" y1="12" x2="28" y2="104" stroke="#E3E4E8" stroke-width="1"/>
    <line x1="28" y1="104" x2="310" y2="104" stroke="#E3E4E8" stroke-width="1"/>
    <text x="14" y="60" text-anchor="middle" font-size="10" fill="#5C6370" font-family="Inter, sans-serif" transform="rotate(-90 14 60)">Temperature</text>
    <text x="169" y="120" text-anchor="middle" font-size="10" fill="#5C6370" font-family="Inter, sans-serif">Time</text>

    <g class="js-cp-active-curve">
      <path d="M 32 90 C 56 88, 72 64, 92 42 C 110 22, 134 20, 158 24 C 186 28, 212 66, 240 82 C 262 92, 286 91, 306 91"
            fill="none" stroke="#C2412D" stroke-width="2.5"/>
      <g class="tl-seg" role="button" tabindex="0" data-cp-stage="mesophilic" aria-pressed="false" aria-label="Mesophilic stage">
        <circle class="js-cp-dot" cx="68" cy="68" r="4.5" fill="#FFFFFF" stroke="#C2412D" stroke-width="2"/>
      </g>
      <g class="tl-seg" role="button" tabindex="0" data-cp-stage="thermophilic" aria-pressed="true" aria-label="Thermophilic stage">
        <circle class="js-cp-dot" cx="136" cy="22" r="6" fill="#C2412D" stroke="#C2412D" stroke-width="2"/>
      </g>
      <g class="tl-seg" role="button" tabindex="0" data-cp-stage="cooling" aria-pressed="false" aria-label="Cooling stage">
        <circle class="js-cp-dot" cx="212" cy="64" r="4.5" fill="#FFFFFF" stroke="#C2412D" stroke-width="2"/>
      </g>
      <g class="tl-seg" role="button" tabindex="0" data-cp-stage="maturation" aria-pressed="false" aria-label="Maturation stage">
        <circle class="js-cp-dot" cx="282" cy="91" r="4.5" fill="#FFFFFF" stroke="#C2412D" stroke-width="2"/>
      </g>
    </g>

    <g class="js-cp-flat-line" style="display:none">
      <line x1="32" y1="90" x2="306" y2="90" stroke="#C2412D" stroke-width="2.5" stroke-dasharray="6 4"/>
      <text x="169" y="80" text-anchor="middle" font-size="11" fill="#5C6370" font-family="Inter, sans-serif">Flat line — no heat rise</text>
    </g>
  </svg>
  <div class="compost-stages" role="group" aria-label="Composting stages">{stage_btns}</div>
  <div class="visual-readout js-cp-readout" aria-live="polite">
    <p><strong>Thermophilic: </strong>{esc(cfg["stages"]["thermophilic"]["text"])}</p>
  </div>
  <ul class="text-equiv js-sr-equiv">{equiv_li}</ul>
  <script type="application/json" class="js-cp-data">{json_payload}</script>
</div>"""


def render_recognition_list(data: dict) -> str:
    ach_by_id = {a["id"]: a for a in data["achievements"].get("items", [])}
    comp_by_id = {c["id"]: c for c in data["competitions"].get("items", [])}

    entries = [
        (f"{comp_by_id['comp-01']['placement']} — {comp_by_id['comp-01']['name']}",
         f"{comp_by_id['comp-01']['date']} · {comp_by_id['comp-01']['organizer']}. {comp_by_id['comp-01']['summary']}"),
        (ach_by_id["ach-01"]["title"],
         f"{ach_by_id['ach-01']['date']} · {ach_by_id['ach-01']['issuer']}. {ach_by_id['ach-01']['detail']}"),
        (f"{comp_by_id['comp-04']['placement']} — {comp_by_id['comp-04']['name']}",
         f"{comp_by_id['comp-04']['date']} · {comp_by_id['comp-04']['organizer']}. {comp_by_id['comp-04']['summary']}"),
        (ach_by_id["ach-02"]["title"],
         f"{ach_by_id['ach-02']['date']} · {ach_by_id['ach-02']['issuer']}. {ach_by_id['ach-02']['summary']}"),
        (f"{comp_by_id['comp-02']['placement']} — {comp_by_id['comp-02']['name']}",
         f"{comp_by_id['comp-02']['date']} · {comp_by_id['comp-02']['organizer']}. {comp_by_id['comp-02']['summary']}"),
        (f"{comp_by_id['comp-03']['placement']} — {comp_by_id['comp-03']['name']}",
         f"{comp_by_id['comp-03']['date']} · {comp_by_id['comp-03']['organizer']}. {comp_by_id['comp-03']['summary']}"),
        (f"{comp_by_id['comp-05']['placement']} — {comp_by_id['comp-05']['name']}",
         f"{comp_by_id['comp-05']['date']} · {comp_by_id['comp-05']['organizer']}. {comp_by_id['comp-05']['summary']}"),
        (f"{comp_by_id['comp-06']['placement']} — {comp_by_id['comp-06']['name']}",
         f"{comp_by_id['comp-06']['date']} · {comp_by_id['comp-06']['organizer']}. {comp_by_id['comp-06']['summary']}"),
    ]
    rows = "".join(
        f'<details class="call-row"><summary><span>{esc(title)}</span>{PLUS_ICON}</summary>'
        f'<p class="call-answer">{esc(detail)}</p></details>'
        for title, detail in entries
    )
    return f'<div class="calls-section"><p class="calls-heading">Tap each for date and event</p>{rows}</div>'


# ---------------------------------------------------------------------------
# Slide & Panel assembly (All 8 slides)
# ---------------------------------------------------------------------------

def build_all_slides(data: dict) -> list[dict]:
    profile = data["profile"]
    exp_by_id = {e["id"]: e for e in data["experience"].get("items", [])}
    proj_by_slug = {p["slug"]: p for p in data["projects"].get("items", [])}

    gr = exp_by_id["exp-00"]
    pl = exp_by_id["exp-01"]
    cp_exp = exp_by_id["exp-00b"]
    cl = proj_by_slug["chess-lens"]
    c360 = proj_by_slug["compost360"]
    cp = proj_by_slug["curiouspi"]
    edu_items = data["education"].get("items", [])
    edu_summary = "; ".join(
        f"{ed['degree']}, {ed['institution']} ({ed['startDate']} – {ed['endDate']})"
        for ed in edu_items[:2]
    )

    # Slide 1: Who I am
    panel_1 = (
        render_panel_stats([
            ("21", "years old"),
            ("~20 mo", "experience"),
            ("MBA '27", "D.E.I., Agra"),
        ])
        + render_who_timeline(exp_by_id)
        + render_narrative([
            ("Problem", "Messy problems across campus waste, city compliance, startup operations, learning, and chess."),
            ("What I did", "Started with people: research first, then building with data, AI, and hardware when needed."),
            ("What happened", "About 20 months of hands-on experience (excludes CuriousPi, MBA dissertation project), plus the B.Voc Director's Medal."),
        ])
        + render_meta_rows([
            ("Education", edu_summary),
            ("Location", profile.get("location", "")),
        ])
        + '<div class="panel-links">'
        + render_link_btn("Email", f"mailto:{profile['email']}", external=False, cls="btn btn-ink")
        + render_link_btn("LinkedIn", profile["website"]["url"], external=True)
        + render_link_btn("GitHub", profile["github"]["url"], external=True)
        + render_link_btn("View in detail", "./details/", external=False, cls="btn btn-outline")
        + "</div>"
    )

    # Slide 2: GradRight (STRICT: no findings, percentages, or internal screens)
    gr_steps = [
        {"label": "Research", "text": "Interviewed around 25 students and parents; wrote the research document used across the company."},
        {"label": "Flows", "text": "Defined how parents and counsellors move through the product."},
        {"label": "Launch", "text": "16 September launch: built the user journeys and notifications, and fixed critical bugs with developers."},
        {"label": "Feedback", "text": "Called users after launch and improved notifications and retention from what they said."},
    ]
    panel_2 = (
        render_panel_stats([
            ("~25", "interviews"),
            ("16 Sep", "launch"),
            ("Jun 2026", "to present"),
        ])
        + render_stepper_widget(
            "From research to feedback",
            gr_steps,
            "#1F4FD8",
            "GradRight product stages",
        )
        + render_narrative([
            ("Problem", "Building a new undergraduate product for India from scratch around how students and parents choose colleges."),
            ("What I did", "Worked directly with the founders across research, parent and counsellor flows, launch journeys, and post-launch user calls."),
            ("What happened", "New product launched on 16 September; ongoing calls with users shape notifications and retention."),
        ])
        + render_meta_rows([
            ("Role", f"{gr['role']} · {gr['organization']}, {gr['location']}"),
            ("Team", "Directly with founders, developers, and engineering."),
            ("Tools", "CleverTap, Mixpanel, Power BI"),
        ])
        + '<div class="panel-links">'
        + render_link_btn("GradRight on LinkedIn", gr["link"], external=True)
        + "</div>"
    )

    # Slide 3: Chess Lens
    cl_links_html = "".join(
        render_link_btn(lbl, url, external=True, cls="btn btn-ink" if i == 0 else "btn btn-outline")
        for i, (lbl, url) in enumerate([
            ("Try ChessLens", cl["websiteUrl"]),
            ("GitHub repo", cl["codeRepository"]),
            ("APK release", cl["downloadUrl"]),
            ("Demo video", "https://youtu.be/hi1pc6OsTMk"),
        ])
    )
    panel_3 = (
        render_panel_stats([
            ("6-7", "testers"),
            ("~140 MB", "app size"),
            ("v1 live", "GPL-3.0"),
        ])
        + render_chess_visual()
        + render_chess_calls()
        + render_narrative([
            ("Problem", cl["problem"]),
            ("What I did", "Built a Flutter app for beginners below about 1,000 rating: moves labelled Best to Blunder, accuracy scores, evaluation graph, PGN import and replay, and optional Gemini AI coaching."),
            ("What happened", "Testers showed the app broke without an API key, so I added rule-based explanations. v1 is live and open source (GPL-3.0)."),
        ])
        + render_meta_rows([
            ("Build", "Solo build · Open source · GPL-3.0"),
            ("Tools", ", ".join(cl.get("skills", []))),
        ])
        + f'<div class="panel-links">{cl_links_html}</div>'
    )

    # Slide 4: Plantables
    panel_4 = (
        render_panel_stats([
            ("10+", "R&D initiatives"),
            ("8,188", "kg CO2e"),
            ("1 yr", "Aug '24 – '25"),
        ])
        + render_plantables_visual()
        + render_narrative([
            ("Problem", "Workers were judged on volume, so careful work went unnoticed. Production was slow, with limited data and resources."),
            ("What I did", "Designed an effort-based score combined with manager and team lead scores. Drafted SOPs, digital attendance, and recognition policies. Designed and 3D-printed moulds and built prototypes. Quantified 8,188 kg CO2e for one large event."),
            ("What happened", "Delivered 10+ R&D initiatives across material innovation, process optimisation, and sustainability analysis."),
        ])
        + render_meta_rows([
            ("Role", f"{pl['role']} · {pl['organization']}, Agra"),
            ("Context", "Sustainability startup funded by IIT Kanpur."),
            ("Tools", ", ".join(pl.get("skills", []))),
        ])
        + '<div class="panel-links">'
        + render_link_btn("Plantables on LinkedIn", pl["link"], external=True)
        + "</div>"
    )

    # Slide 5: Compost360
    panel_5 = (
        render_panel_stats([
            ("2", "sensor types"),
            ("3rd Prize", "Anveshna"),
            ("Prototype", "not deployed"),
        ])
        + render_compost_visual()
        + render_narrative([
            ("Problem", c360["problem"]),
            ("What I did", "Built a device that fits existing composters using DS18B20 temperature and capacitive moisture sensors, a Python/Flask backend, and K-Nearest Neighbors to classify composting stages."),
            ("What happened", "Collected data from real compost on the Dayalbagh campus and the system worked. Won 3rd Prize at Anveshna regional (30 Jan 2025). Nagar Nigam officers liked the pitch but were transferred before a field pilot — still a prototype."),
        ])
        + render_meta_rows([
            ("Mentor", "Dr. Yogita Jain"),
            ("Sensors", "DS18B20 temperature, capacitive moisture"),
            ("Tools", ", ".join(c360.get("skills", []))),
        ])
        + '<div class="panel-links">'
        + render_link_btn("Compost360 on GitHub", c360["proofLinks"][0]["url"], external=True, cls="btn btn-ink")
        + render_link_btn("Case study page", "./projects/compost360/", external=False)
        + "</div>"
    )

    # Slide 6: CuriousPi
    cp_steps = [
        {"label": "Problem", "text": "Children seemed to be losing curiosity with early phone use."},
        {"label": "Survey", "text": "Google Form survey of 75+ parents (parent = customer, child = consumer)."},
        {"label": "Program", "text": "Ran a 5-week Sunday-to-Sunday program with 3 students, designed with an education faculty professor. Their questions improved after week three (an early signal)."},
        {"label": "Pivot", "text": "Pitching parents directly was hard, so we built a tutor-finding platform, which peaked at 20+ tutors."},
    ]
    panel_6 = (
        render_panel_stats([
            ("75+", "parents surveyed"),
            ("3", "students tried"),
            ("20+", "tutors listed"),
        ])
        + '<p class="stats-note">Separate facts, not a funnel.</p>'
        + render_stepper_widget(
            "From problem to pivot",
            cp_steps,
            "#8A5A00",
            "CuriousPi stages",
        )
        + '<div class="planned-note"><strong>Planned (not built): </strong>An AI bot, likely on WhatsApp, that answers questions and tracks how students\' questions deepen.</div>'
        + render_narrative([
            ("Problem", cp["problem"]),
            ("What I did", "Led a team of 8 on this MBA dissertation project (Sep 2025 – paused; not counted in ~20 months). Designed the website, surveyed 75+ parents, ran the 5-week program, and built the tutor-finding platform."),
            ("What happened", "3 students completed the program with an early signal after week three; the tutor platform peaked at 20+ tutors. Paused during the GradRight internship; restart planned on return to college."),
        ])
        + render_meta_rows([
            ("Role", f"{cp_exp['role']} (not counted in ~20 mo)"),
            ("Team", "8 people"),
            ("Status", "Paused (website currently closed)"),
            ("Tools", ", ".join(cp.get("skills", []))),
        ])
        + '<div class="panel-links">'
        + render_link_btn("CuriousPi on LinkedIn", cp["proofLinks"][0]["url"], external=True, cls="btn btn-ink")
        + render_link_btn("Case study page", "./projects/curiouspi/", external=False)
        + "</div>"
    )

    # Slide 7: Recognition
    panel_7 = (
        render_panel_stats([
            ("Rank 1", "IIT Delhi"),
            ("8.6/10", "Director's Medal"),
            ("3rd", "Anveshna"),
        ])
        + render_recognition_list(data)
        + '<div class="panel-proof-grid">'
        + '<figure class="panel-proof-fig">'
        + '<img src="./assets/images/directors-medal-2026.jpg" alt="Varun Dev Sharma receiving the Director\'s Medal at D.E.I. 44th Convocation, 4 April 2026" width="1400" height="1000">'
        + "<figcaption>Director's Medal · Apr 2026</figcaption></figure>"
        + '<figure class="panel-proof-fig">'
        + '<img src="./assets/images/anveshna-2025.jpg" alt="Team and mentored school students holding the 3rd Prize cheque for Compost360 at Anveshna regional, amount blurred" width="1400" height="934">'
        + "<figcaption>Anveshna 3rd Prize · 30 Jan 2025</figcaption></figure>"
        + "</div>"
        + render_meta_rows([
            ("Volunteering", "National Service Scheme (NSS), Muskurahat & Rekart (Dec 2022 – Present)"),
        ])
    )

    # Slide 8: Let's talk (no Know more panel)
    talk_actions = (
        render_link_btn("Email", f"mailto:{profile['email']}", external=False, cls="btn btn-primary")
        + render_link_btn("LinkedIn", profile["website"]["url"], external=True, cls="btn btn-outline")
        + f'<a class="text-link" href="./details/">View in detail</a>'
    )

    return [
        {
            "num": 1,
            "slug": "who-i-am",
            "accent": "neutral",
            "chapter": "Who I am",
            "title": "I find problems, then build the fix.",
            "body": "I'm 21, with about 20 months of experience.",
            "visual_html": (
                '<div class="slide-visual">'
                '<div class="slide-big-figure">'
                '<span class="big-number">~20</span>'
                '<span class="big-number-caption">months of experience</span>'
                "</div></div>"
            ),
            "panel_title": "Who I am",
            "panel_html": panel_1,
        },
        {
            "num": 2,
            "slug": "gradright",
            "accent": "gradright",
            "chapter": "GradRight",
            "title": "25 interviews became a new product.",
            "body": "I worked directly with the founders.",
            "visual_html": (
                '<div class="slide-visual">'
                '<div class="slide-photo-frame">'
                '<img class="slide-photo slide-photo--gradright" src="./assets/images/gradright-desk.jpg" '
                'alt="Varun Dev Sharma at his desk at GradRight with both monitors blurred" width="1049" height="1400">'
                "</div></div>"
            ),
            "panel_title": "GradRight",
            "panel_html": panel_2,
        },
        {
            "num": 3,
            "slug": "chess-lens",
            "accent": "chess",
            "chapter": "Chess Lens",
            "title": "I lost 10 games. Why?",
            "body": "So I built an app that explains it.",
            "visual_html": (
                '<div class="slide-visual slide-visual--square">'
                '<div class="slide-photo-frame">'
                '<img class="slide-photo slide-photo--chess" src="./assets/images/projects/chess-lens/chess-lens-icon.jpg" '
                'alt="Chess Lens brand icon: white chess pawn wearing black glasses" width="1080" height="1080">'
                "</div></div>"
            ),
            "panel_title": "Chess Lens",
            "panel_html": panel_3,
        },
        {
            "num": 4,
            "slug": "plantables",
            "accent": "plantables",
            "chapter": "Plantables",
            "title": "Careful work went unnoticed.",
            "body": "I designed a score that counted effort.",
            "visual_html": (
                '<div class="slide-visual">'
                '<div class="slide-big-figure">'
                '<span class="big-number">10+</span>'
                '<span class="big-number-caption">R&amp;D initiatives</span>'
                "</div></div>"
            ),
            "panel_title": "Plantables",
            "panel_html": panel_4,
        },
        {
            "num": 5,
            "slug": "compost360",
            "accent": "compost",
            "chapter": "Compost360",
            "title": "Is that compost real?",
            "body": "I built a sensor device to check.",
            "visual_html": (
                '<div class="slide-visual">'
                '<div class="slide-photo-frame">'
                '<img class="slide-photo slide-photo--portrait" src="./assets/images/projects/compost360/compost360-device.jpg" '
                'alt="Compost360 sensor hardware device prototype held in hand" width="903" height="1200">'
                "</div></div>"
            ),
            "panel_title": "Compost360",
            "panel_html": panel_5,
        },
        {
            "num": 6,
            "slug": "curiouspi",
            "accent": "curiouspi",
            "chapter": "CuriousPi",
            "title": "Good idea, hard to sell.",
            "body": "So we changed who did the selling.",
            "visual_html": (
                '<div class="slide-visual">'
                '<div class="slide-photo-frame">'
                '<img class="slide-photo slide-photo--landscape" src="./assets/images/projects/curiouspi/curiouspi-website.jpg" '
                'alt="Laptop showing the CuriousPi Curiosity Sessions webpage" width="1400" height="1054">'
                "</div></div>"
            ),
            "panel_title": "CuriousPi",
            "panel_html": panel_6,
        },
        {
            "num": 7,
            "slug": "recognition",
            "accent": "neutral",
            "chapter": "Recognition",
            "title": "IIT Delhi case competition winner.",
            "body": "Also Director's Medal and Anveshna 3rd Prize.",
            "visual_html": (
                '<div class="slide-visual">'
                '<div class="slide-photo-frame">'
                '<img class="slide-photo slide-photo--portrait" src="./assets/images/iit-delhi-2026.jpg" '
                'alt="Varun Dev Sharma in front of the Indian Institute of Technology Delhi building" width="1053" height="1400">'
                "</div></div>"
            ),
            "panel_title": "Recognition",
            "panel_html": panel_7,
        },
        {
            "num": 8,
            "slug": "lets-talk",
            "accent": "neutral",
            "chapter": "Let's talk",
            "title": "Let's talk.",
            "body": profile.get("email", ""),
            "actions_html": talk_actions,
            "visual_html": (
                '<div class="slide-visual slide-visual--square">'
                '<div class="slide-photo-frame">'
                f'<img class="slide-photo slide-photo--chess" src="{esc(safe_url(profile.get("avatar")) or "./assets/images/profile-photo.jpg")}" '
                f'alt="Portrait of {esc(profile.get("displayName", "Varun Dev Sharma"))}" width="640" height="640">'
                "</div></div>"
            ),
            "panel_title": "",
            "panel_html": "",
        },
    ]


def generate_index_html(data: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    display_name = profile.get("displayName", "Varun Dev Sharma")
    name_line = profile.get("nameLine", "Varun Dev Sharma | Product & Analytics")
    avatar = safe_url(profile.get("avatar")) or "./assets/images/profile-photo.jpg"
    last_updated = profile.get("lastUpdated", "2026-12-27")

    slides = build_all_slides(data)
    total = len(slides)

    ld = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "dateModified": last_updated,
        "url": site_url,
        "mainEntity": person_json_ld(data),
    }

    progress_html = "".join(
        f'<button type="button" class="progress-seg{" is-active" if i == 0 else ""}" '
        f'data-go="{i}" aria-label="Go to slide {s["num"]}: {esc(s["chapter"])}" '
        f'aria-current="{"step" if i == 0 else "false"}">'
        '<span class="progress-seg-bar"></span></button>'
        for i, s in enumerate(slides)
    )

    slides_html = []
    for i, s in enumerate(slides):
        num = s["num"]
        has_panel = bool(s.get("panel_html"))
        if s.get("actions_html"):
            actions_block = f'<div class="slide-actions">{s["actions_html"]}</div>'
        elif has_panel:
            actions_block = (
                f'<div class="slide-actions">'
                f'<a class="btn btn-ink js-open-panel" href="#panel-{num}" data-slide-idx="{i}" '
                f'aria-expanded="false" aria-controls="panel-{num}">Know more</a>'
                f"</div>"
            )
        else:
            actions_block = ""

        panel_block = ""
        if has_panel:
            panel_block = f"""
        <aside class="know-panel" id="panel-{num}" role="dialog" aria-modal="true" aria-labelledby="panel-title-{num}" data-accent="{esc(s["accent"])}" aria-hidden="true">
          <div class="panel-header">
            <div class="panel-heading-group">
              <span class="panel-kicker">Know more</span>
              <h3 class="panel-title" id="panel-title-{num}">{esc(s["panel_title"])}</h3>
            </div>
            <button type="button" class="panel-close" aria-label="Close {esc(s["panel_title"])} details">{CLOSE_ICON}<span>Close</span></button>
          </div>
          <div class="panel-body">
            {s["panel_html"]}
          </div>
        </aside>"""

        slides_html.append(f"""      <article class="slide-entry{" is-active" if i == 0 else ""}" id="story-{num}" data-slide="{num}" data-accent="{esc(s["accent"])}" aria-label="{esc(s["chapter"])}">
        <div class="slide-layout">
          <div class="slide-copy">
            <p class="slide-chapter">{esc(s["chapter"])}</p>
            <h2 class="slide-title">{esc(s["title"])}</h2>
            <p class="slide-body">{esc(s["body"])}</p>
            {actions_block}
          </div>
          {s["visual_html"]}
        </div>{panel_block}
      </article>""")

    project_alt_links = "\n".join(
        f'  <link rel="alternate" type="text/html" href="./projects/{esc(p["slug"])}/" title="{esc(p["shortTitle"])}">'
        for p in data["projects"].get("items", [])
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(name_line)}</title>
  <meta name="description" content="{esc(profile.get('summary', ''))}">
  <meta name="author" content="{esc(display_name)}">
  <meta name="robots" content="index, follow">
  <meta name="google-site-verification" content="ZlgjjXDEqUTOeEYl9gBoo7s-CA_JqIEXYgzNgac6bZI" />
  <meta name="theme-color" content="#FAFAF8">
  <script>document.documentElement.classList.add("js");</script>

  <meta property="og:type" content="profile">
  <meta property="og:title" content="{esc(name_line)}">
  <meta property="og:description" content="{esc(profile.get('summary', ''))}">
  <meta property="og:image" content="{esc(site_url + 'assets/images/profile-photo.jpg')}">

  <link rel="icon" type="image/svg+xml" href="./assets/icons/favicon.svg">
  <link rel="canonical" href="{esc(site_url)}">
  <link rel="alternate" type="text/html" href="./details/" title="Full Details">
  <link rel="alternate" type="text/plain" href="./llms.txt" title="LLM Discovery Guide">
  <link rel="alternate" type="text/plain" href="./llms-full.txt" title="Full Portfolio Context">
  <link rel="alternate" type="application/json" href="./data/profile.json" title="Profile JSON">
  <link rel="alternate" type="application/json" href="./data/experience.json" title="Experience JSON">
  <link rel="alternate" type="application/json" href="./data/projects.json" title="Projects JSON">
  <link rel="alternate" type="application/json" href="./data/education.json" title="Education JSON">
  <link rel="alternate" type="application/json" href="./data/achievements.json" title="Achievements JSON">
  <link rel="alternate" type="application/json" href="./data/competitions.json" title="Competitions JSON">
  <link rel="alternate" type="application/json" href="./data/skills.json" title="Skills JSON">
  <link rel="alternate" type="application/json" href="./data/conversations.json" title="Conversations JSON">
{project_alt_links}
  <link rel="sitemap" type="application/xml" href="./sitemap.xml" title="Sitemap">

  <script type="application/ld+json">
  {json.dumps(ld, indent=2, ensure_ascii=False)}
  </script>

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="./css/style.css">
</head>
<body class="is-home-view">
  <a class="skip-link" href="#story-1">Skip to story</a>

  <!-- Layer 1: Home -->
  <section class="home-screen" id="home" aria-label="Introduction">
    <header class="home-header">
      <a class="home-brand" href="./">{esc(display_name)}</a>
      <a class="home-agent-link" href="./llms-full.txt">For AI agents</a>
    </header>
    <main class="home-main">
      <div class="home-copy">
        <h1 class="home-headline">I turn messy problems into products.</h1>
        <p class="home-sub">Varun Dev Sharma · Product Intern at GradRight · MBA at DEI '27</p>
        <div class="home-actions">
          <a class="btn btn-primary" href="#story/1" id="btn-start-story">See my story</a>
          <a class="text-link" href="./details/" id="btn-view-detail">View in detail</a>
        </div>
      </div>
      <div class="home-media">
        <img class="home-photo" src="{esc(avatar)}" alt="Portrait of {esc(display_name)}" width="640" height="640">
      </div>
    </main>
  </section>

  <!-- Layers 2 & 3: Story Deck & Know More Panels -->
  <section class="deck" id="story-deck" aria-label="Portfolio story" data-accent="neutral">
    <div class="sr-only" id="deck-live" aria-live="polite" aria-atomic="true"></div>

    <div class="deck-chrome">
      <div class="deck-progress" role="group" aria-label="Story progress">{progress_html}</div>
      <div class="deck-bar">
        <span class="deck-counter" id="deck-counter">01 / 0{total}</span>
        <a class="deck-close" id="deck-close-btn" href="#home">{CLOSE_ICON}<span>Close</span></a>
      </div>
    </div>

    <div class="deck-stage" id="deck-stage">
      <button type="button" class="deck-tap deck-tap-prev" id="deck-tap-prev" aria-label="Previous slide" tabindex="-1"></button>
      <button type="button" class="deck-tap deck-tap-next" id="deck-tap-next" aria-label="Next slide" tabindex="-1"></button>

      <button type="button" class="deck-arrow deck-arrow-prev" id="deck-prev-btn" aria-label="Previous slide">{ARROW_LEFT_ICON}</button>
      <button type="button" class="deck-arrow deck-arrow-next" id="deck-next-btn" aria-label="Next slide">{ARROW_RIGHT_ICON}</button>

{chr(10).join(slides_html)}
    </div>

    <div class="deck-mobile-nav">
      <button type="button" class="btn btn-outline" id="deck-mobile-prev">Back</button>
      <span class="deck-mobile-hint" id="deck-mobile-hint">01 / 0{total}</span>
      <button type="button" class="btn btn-outline" id="deck-mobile-next">Next</button>
    </div>

    <div class="panel-backdrop" id="panel-backdrop" aria-hidden="true"></div>
  </section>

  <script src="./js/app.js" defer></script>
</body>
</html>
"""


def generate_details_html(data: dict) -> str:
    profile = data["profile"]
    display_name = profile.get("displayName", "Varun Dev Sharma")
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    projects = data["projects"].get("items", [])
    primary = [p for p in projects if not p.get("agentOnly")]
    other = [p for p in projects if p.get("agentOnly")]

    def render_proj_entry(p: dict) -> str:
        meta = " · ".join(x for x in [p.get("category", ""), p.get("year", ""), p.get("status", "")] if x)
        parts = [
            f'<article class="doc-entry" id="proj-{esc(p["slug"])}">',
            f'<h3>{esc(p["title"])}</h3>',
            f'<p class="doc-meta">{esc(meta)}</p>',
        ]
        if p.get("summary"):
            parts.append(f'<p>{esc(p["summary"])}</p>')
        if p.get("problem"):
            parts.append(f'<p><strong>Problem:</strong> {esc(p["problem"])}</p>')
        if p.get("role"):
            parts.append(f'<p><strong>Role:</strong> {esc(p["role"])}</p>')
        if p.get("whatIDid"):
            li = "".join(f"<li>{esc(w)}</li>" for w in p["whatIDid"])
            parts.append(f'<ul class="doc-list">{li}</ul>')
        if p.get("result"):
            li = "".join(f"<li>{esc(r)}</li>" for r in p["result"])
            parts.append(f'<ul class="doc-list">{li}</ul>')
        if p.get("planned"):
            li = "".join(f"<li>Planned (not built): {esc(x)}</li>" for x in p["planned"])
            parts.append(f'<ul class="doc-list">{li}</ul>')
        links = [f'<a href="../projects/{esc(p["slug"])}/">Case study page</a>']
        for lk in p.get("proofLinks", []):
            u = safe_url(lk.get("url"))
            if u:
                links.append(f'<a href="{esc(u)}" target="_blank" rel="noopener noreferrer">{esc(lk["label"])}</a>')
        parts.append(f'<div class="doc-links">{"".join(links)}</div>')
        parts.append("</article>")
        return "".join(parts)

    exp_entries = []
    for e in data["experience"].get("items", []):
        dates = f"{e.get('startDate', '')} – {e.get('endDate', '')}".strip(" –")
        meta = " · ".join(x for x in [e.get("organization", ""), e.get("type", ""), dates, e.get("location", "")] if x)
        hl = "".join(f"<li>{esc(h)}</li>" for h in e.get("highlights", []))
        hl_html = f'<ul class="doc-list">{hl}</ul>' if hl else ""
        note_html = f'<p class="doc-meta">{esc(e["storyNote"])}</p>' if e.get("storyNote") else ""
        lk = safe_url(e.get("link"))
        lk_html = f'<div class="doc-links"><a href="{esc(lk)}" target="_blank" rel="noopener noreferrer">{esc(e.get("organization", ""))} on LinkedIn</a></div>' if lk else ""
        exp_entries.append(
            f'<article class="doc-entry">'
            f'<h3>{esc(e.get("displayTitle") or e.get("role", ""))}</h3>'
            f'<p class="doc-meta">{esc(meta)}</p>'
            f'<p>{esc(e.get("headline") or e.get("summary", ""))}</p>'
            f"{hl_html}{note_html}{lk_html}</article>"
        )

    edu_entries = "".join(
        f'<article class="doc-entry">'
        f'<h3>{esc(ed.get("degree", ""))}</h3>'
        f'<p class="doc-meta">{esc(ed.get("institution", ""))} · {esc(ed.get("startDate", ""))} – {esc(ed.get("endDate", ""))}</p>'
        f'<p>{esc(ed.get("grade", ""))}</p></article>'
        for ed in data["education"].get("items", [])
    )

    skills_entries = "".join(
        f'<article class="doc-entry">'
        f'<h3>{esc(g["name"])}</h3>'
        f'<p>{esc(", ".join(g["items"]))}.</p></article>'
        for g in data["skills"].get("groups", [])
    )

    awards_li = [
        f'<li><strong>{esc(a["title"])}</strong> — {esc(a["issuer"])} ({esc(a["date"])}). {esc(a.get("detail") or a.get("summary", ""))}</li>'
        for a in data["achievements"].get("items", [])
        if a.get("category", "").lower() != "volunteering"
    ] + [
        f'<li><strong>{esc(c["placement"])}</strong> — {esc(c["name"])}, {esc(c["organizer"])} ({esc(c["date"])}). {esc(c.get("summary", ""))}</li>'
        for c in data["competitions"].get("items", [])
    ]

    email = profile.get("email", "")
    linkedin = safe_url(profile.get("website", {}).get("url"))
    github = safe_url(profile.get("github", {}).get("url"))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Details — {esc(display_name)}</title>
  <meta name="description" content="Complete plain-text portfolio details for {esc(display_name)}: case studies, experience, education, skills, awards, and contact.">
  <meta name="robots" content="index, follow">
  <link rel="icon" type="image/svg+xml" href="../assets/icons/favicon.svg">
  <link rel="canonical" href="{esc(site_url)}details/">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../css/style.css">
</head>
<body>
  <main class="doc-shell">
    <header class="doc-header">
      <a class="doc-brand" href="../">{esc(display_name)}</a>
      <nav class="doc-nav" aria-label="Primary">
        <a href="../#story/1">See story</a>
        <a href="../llms-full.txt">For AI agents</a>
      </nav>
    </header>

    <div class="doc-hero">
      <h1>Details</h1>
      <p class="doc-lead">{esc(profile.get("summary", ""))}</p>
    </div>

    <nav class="jump-bar" aria-label="Jump to section">
      <a href="#case-studies">Case studies</a>
      <a href="#experience">Experience</a>
      <a href="#education">Education</a>
      <a href="#skills">Skills</a>
      <a href="#awards">Awards</a>
      <a href="#other-projects">Other projects</a>
      <a href="#contact">Contact</a>
    </nav>

    <section class="doc-section" id="case-studies">
      <h2>Case studies</h2>
      {"".join(render_proj_entry(p) for p in primary)}
    </section>

    <section class="doc-section" id="experience">
      <h2>Experience</h2>
      {"".join(exp_entries)}
    </section>

    <section class="doc-section" id="education">
      <h2>Education</h2>
      {edu_entries}
    </section>

    <section class="doc-section" id="skills">
      <h2>Skills</h2>
      {skills_entries}
    </section>

    <section class="doc-section" id="awards">
      <h2>Awards and competitions</h2>
      <ul class="doc-list">{"".join(awards_li)}</ul>
    </section>

    <section class="doc-section" id="other-projects">
      <h2>Other projects</h2>
      {"".join(render_proj_entry(p) for p in other)}
    </section>

    <section class="doc-section" id="contact">
      <h2>Contact</h2>
      <p>Location: {esc(profile.get("location", ""))}</p>
      <div class="doc-links">
        <a href="mailto:{esc(email)}">{esc(email)}</a>
        <a href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
        <a href="{esc(github)}" target="_blank" rel="noopener noreferrer">GitHub</a>
      </div>
    </section>
  </main>
  {render_footer(profile, "../")}
</body>
</html>
"""


def generate_projects_index(data: dict) -> str:
    profile = data["profile"]
    display_name = profile.get("displayName", "Varun Dev Sharma")
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    primary = [p for p in data["projects"].get("items", []) if not p.get("agentOnly")]

    cards = "".join(
        f'<article class="cs-section">'
        f'<h2><a class="cs-proof-link" href="./{esc(p["slug"])}/">{esc(p["shortTitle"])}</a></h2>'
        f'<p>{esc(p["summary"])}</p>'
        f"</article>"
        for p in primary
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Projects — {esc(display_name)}</title>
  <meta name="robots" content="index, follow">
  <link rel="icon" type="image/svg+xml" href="../assets/icons/favicon.svg">
  <link rel="canonical" href="{esc(site_url)}projects/">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../css/style.css">
</head>
<body>
  <main class="page-shell cs-shell">
    <nav class="cs-breadcrumb"><a href="../index.html">{esc(display_name)}</a> / <span>Projects</span></nav>
    <div class="cs-article">
      <header class="cs-hero"><h1>Projects</h1><p class="cs-lead">Static case-study pages readable without JavaScript.</p></header>
      {cards}
    </div>
  </main>
  {render_footer(profile, "../")}
</body>
</html>
"""


def generate_project_page(data: dict, p: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    slug = p["slug"]
    page_url = f"{site_url}projects/{slug}/"
    display_name = profile.get("displayName", "Varun Dev Sharma")
    media_items = [m for m in p.get("media", []) if is_raster(m.get("src"))]

    cw = {
        "@type": "CreativeWork",
        "name": p["title"],
        "url": page_url,
        "description": p.get("summary", ""),
        "keywords": ", ".join(p.get("skills", [])),
        "author": {"@id": site_url + "#person"},
    }
    if p.get("license"):
        cw["license"] = p["license"]
    same_as = [safe_url(pl.get("url")) for pl in p.get("proofLinks", []) if safe_url(pl.get("url"))]
    if same_as and (p.get("websiteUrl") or p.get("downloadUrl")):
        cw["sameAs"] = same_as
    graph = [cw]
    if p.get("websiteUrl") or p.get("downloadUrl"):
        app = {
            "@type": "SoftwareApplication",
            "name": p["shortTitle"],
            "url": p.get("websiteUrl") or page_url,
            "operatingSystem": "Android, Web",
            "applicationCategory": "GameApplication",
            "author": {"@id": site_url + "#person"},
        }
        if p.get("downloadUrl"):
            app["downloadUrl"] = p["downloadUrl"]
        if p.get("codeRepository"):
            app["codeRepository"] = p["codeRepository"]
        if p.get("license"):
            app["license"] = p["license"]
        graph.append(app)
    graph.append(
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": display_name, "item": site_url},
                {"@type": "ListItem", "position": 2, "name": "Projects", "item": site_url + "projects/"},
                {"@type": "ListItem", "position": 3, "name": p["shortTitle"], "item": page_url},
            ],
        }
    )

    ld = {"@context": "https://schema.org", "@graph": graph}

    gallery = "".join(
        f'<figure class="cs-figure"><img src="{esc(root_rel(m["src"], "../../"))}" alt="{esc(m["alt"])}">'
        f'<figcaption>{esc(m.get("description", ""))}</figcaption></figure>'
        for m in media_items
    )

    sections = []
    if p.get("problem"):
        sections.append(f'<section class="cs-section"><h2>Problem</h2><p>{esc(p["problem"])}</p></section>')
    if p.get("role"):
        sections.append(f'<section class="cs-section"><h2>My role</h2><p>{esc(p["role"])}</p></section>')
    if p.get("whatIDid"):
        li = "".join(f"<li>{esc(w)}</li>" for w in p["whatIDid"])
        sections.append(f'<section class="cs-section"><h2>What I did</h2><ul>{li}</ul></section>')
    if p.get("result"):
        li = "".join(f"<li>{esc(r)}</li>" for r in p["result"])
        sections.append(f'<section class="cs-section"><h2>Result</h2><ul>{li}</ul></section>')
    if p.get("planned"):
        li = "".join(f"<li>{esc(x)}</li>" for x in p["planned"])
        sections.append(f'<section class="cs-section"><h2>Planned (not built)</h2><ul>{li}</ul></section>')
    if p.get("skills"):
        sections.append(f'<section class="cs-section"><h2>Skills</h2><p>{esc(", ".join(p["skills"]))}.</p></section>')
    if p.get("proofLinks"):
        li = "".join(
            f'<li><a class="cs-proof-link" href="{esc(safe_url(pl["url"]))}" target="_blank" rel="noopener noreferrer">{esc(pl["label"])}</a></li>'
            for pl in p["proofLinks"] if safe_url(pl.get("url"))
        )
        sections.append(f'<section class="cs-section"><h2>Links</h2><ul class="cs-proof-list">{li}</ul></section>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(p["shortTitle"])} — {esc(display_name)}</title>
  <meta name="description" content="{esc(p.get('summary', ''))}">
  <meta name="robots" content="index, follow">
  <link rel="icon" type="image/svg+xml" href="../../assets/icons/favicon.svg">
  <link rel="canonical" href="{esc(page_url)}">
  <script type="application/ld+json">
  {json.dumps(ld, indent=2, ensure_ascii=False)}
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../../css/style.css">
</head>
<body>
  <main class="page-shell cs-shell">
    <nav class="cs-breadcrumb"><a href="../../index.html">{esc(display_name)}</a> / <a href="../">Projects</a> / <span>{esc(p["shortTitle"])}</span></nav>
    <article class="cs-article">
      <header class="cs-hero">
        <p class="entry-meta">{esc(" · ".join(x for x in [p.get("category", ""), p.get("year", ""), p.get("status", "")] if x))}</p>
        <h1>{esc(p["title"])}</h1>
        <p class="cs-lead">{esc(p.get("summary", ""))}</p>
      </header>
      {gallery}
      {"".join(sections)}
    </article>
  </main>
  {render_footer(profile, "../../")}
</body>
</html>
"""


def generate_llms_txt(data: dict) -> str:
    profile = data["profile"]
    projects = data["projects"].get("items", [])
    primary = [p for p in projects if not p.get("agentOnly")]
    other = [p for p in projects if p.get("agentOnly")]

    lines = [
        f"# {profile['nameLine']}",
        "",
        f"> {profile['brandLine']} Story arc: campus waste -> city waste -> sustainability startup -> MBA and products -> helping students choose colleges.",
        "",
        "No JavaScript is required to read any page on this site.",
        "",
        "## Primary Projects",
        "",
    ]
    for p in primary:
        lines.append(f"- [{p['title']}](projects/{p['slug']}/): {p['summary']}")

    lines.extend(["", "## Other projects", ""])
    for p in other:
        lines.append(f"- [{p['title']}](projects/{p['slug']}/): {p['summary']}")

    lines.extend([
        "",
        "## Files",
        "",
        "- [details/](details/): Plain single-page summary with everything.",
        "- [llms-full.txt](llms-full.txt): Full plain-text context.",
        "- [sitemap.xml](sitemap.xml): XML sitemap.",
        "- [data/profile.json](data/profile.json), [experience.json](data/experience.json), [projects.json](data/projects.json), [education.json](data/education.json), [achievements.json](data/achievements.json), [competitions.json](data/competitions.json), [skills.json](data/skills.json), [conversations.json](data/conversations.json).",
        "",
    ])
    return "\n".join(lines)


def generate_llms_full_txt(data: dict) -> str:
    profile = data["profile"]
    projects = data["projects"].get("items", [])
    primary = [p for p in projects if not p.get("agentOnly")]
    other = [p for p in projects if p.get("agentOnly")]

    lines = [
        f"# {profile['nameLine']}",
        "",
        f"> {profile['brandLine']}",
        "",
        "## Profile",
        f"- Name: {profile['displayName']}",
        f"- Handle: @{profile['username']}",
        f"- Location: {profile['location']}",
        f"- Email: {profile['email']}",
        f"- LinkedIn: {profile['website']['url']}",
        f"- GitHub: {profile['github']['url']}",
        "",
    ]
    for b in profile["bio"]:
        lines.append(f"- {b}")

    lines.extend(["", "## Experience", ""])
    for e in data["experience"].get("items", []):
        exp_heading = e.get("displayTitle") or f"{e['organization']} — {e['role']} ({e['startDate']} – {e['endDate']})"
        lines.append(f"### {exp_heading}")
        lines.append(f"- Organization: {e['organization']}")
        lines.append(f"- Type: {e.get('type', '')}")
        if e.get("headline"):
            lines.append(f"- Headline: {e['headline']}")
        has_prob_hl = any(str(h).lower().startswith("problem:") for h in e.get("highlights", []))
        if e.get("problem") and not has_prob_hl:
            lines.append(f"- Problem: {e['problem']}")
        if e.get("solution"):
            lines.append(f"- What I built / did: {e['solution']}")
        elif not e.get("headline") and e.get("summary"):
            lines.append(f"- Summary: {e['summary']}")
        for h in e.get("highlights", []):
            lines.append(f"- {h}")
        if e.get("agentDetails"):
            lines.append("- Full detail:")
            for ad in e["agentDetails"]:
                lines.append(f"  - {ad}")
        if e.get("storyNote"):
            lines.append(f"- Note: {e['storyNote']}")
        if e.get("link"):
            lines.append(f"- Link: {e['link']}")
        lines.append("")

    def write_proj_section(heading: str, items: list[dict]) -> None:
        lines.extend([heading, ""])
        for p in items:
            lines.append(f"### {p['title']}")
            lines.append(f"- URL: projects/{p['slug']}/")
            lines.append(f"- Dates / Status: {p.get('year', '')} · {p.get('status', '')}")
            if p.get("headline"):
                lines.append(f"- Headline: {p['headline']}")
            elif p.get("summary"):
                lines.append(f"- Summary: {p['summary']}")
            if p.get("problem"):
                lines.append(f"- Problem: {p['problem']}")
            if p.get("role"):
                lines.append(f"- My role: {p['role']}")
            for w in p.get("whatIDid", []):
                lines.append(f"- Did: {w}")
            for r in p.get("result", []):
                lines.append(f"- Result: {r}")
            for pl in p.get("planned", []):
                lines.append(f"- Planned: {pl}")
            if p.get("agentDetails"):
                lines.append("- Full detail:")
                for ad in p["agentDetails"]:
                    lines.append(f"  - {ad}")
            for lk in p.get("proofLinks", []):
                lines.append(f"- Link: {lk['label']} — {lk['url']}")
            for m in p.get("media", []):
                lines.append(f"- Media ({m['kind']}): {m.get('description') or m.get('alt', '')}")
            lines.append("")

    write_proj_section("## Projects", primary)
    write_proj_section("## Other projects", other)

    lines.extend(["## Education", ""])
    for ed in data["education"].get("items", []):
        lines.append(f"- {ed['degree']}, {ed['institution']} ({ed['startDate']} – {ed['endDate']}) · {ed['grade']}")

    lines.extend(["", "## Awards and competitions", ""])
    for a in data["achievements"].get("items", []):
        if a.get("category", "").lower() == "volunteering":
            continue
        lines.append(f"- {a['title']} — {a['issuer']} ({a['date']}): {a.get('detail') or a['summary']}")
    for c in data["competitions"].get("items", []):
        lines.append(f"- {c['placement']} — {c['name']}, {c['organizer']} ({c['date']}): {c['summary']}")

    lines.extend(["", "## Skills", ""])
    for g in data["skills"].get("groups", []):
        lines.append(f"- {g['name']}: {', '.join(g['items'])}")

    lines.append("")
    return "\n".join(lines)


def generate_sitemap(data: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    lastmod = profile.get("lastUpdated", "2026-12-23")
    entries = [
        (site_url, "1.0"),
        (site_url + "details/", "0.9"),
        (site_url + "projects/", "0.9"),
        *[(f"{site_url}projects/{p['slug']}/", "0.8") for p in data["projects"].get("items", [])],
        (site_url + "llms.txt", "0.9"),
        (site_url + "llms-full.txt", "0.9"),
        *[(f"{site_url}data/{n}", "0.6") for n in ("profile.json", "experience.json", "projects.json", "education.json", "achievements.json", "competitions.json", "skills.json", "conversations.json")],
    ]
    body = "\n".join(
        f"  <url>\n    <loc>{xml_escape(u)}</loc>\n    <lastmod>{xml_escape(lastmod)}</lastmod>\n    <priority>{pr}</priority>\n  </url>"
        for u, pr in entries
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'


def main() -> None:
    data = {
        k: load_json(f"{k}.json")
        for k in ("profile", "experience", "projects", "education", "achievements", "competitions", "skills", "conversations")
    }
    (ROOT / "index.html").write_text(generate_index_html(data), encoding="utf-8")
    DETAILS_DIR.mkdir(parents=True, exist_ok=True)
    (DETAILS_DIR / "index.html").write_text(generate_details_html(data), encoding="utf-8")
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    (PROJECTS_DIR / "index.html").write_text(generate_projects_index(data), encoding="utf-8")
    for p in data["projects"].get("items", []):
        d = PROJECTS_DIR / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(generate_project_page(data, p), encoding="utf-8")
    (ROOT / "llms.txt").write_text(generate_llms_txt(data), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(generate_llms_full_txt(data), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(generate_sitemap(data), encoding="utf-8")
    print("Built index.html, details/, projects/, llms.txt, llms-full.txt, sitemap.xml.")


if __name__ == "__main__":
    main()
