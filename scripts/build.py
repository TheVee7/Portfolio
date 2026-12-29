#!/usr/bin/env python3
"""Single-source-of-truth static site generator.
Reads data/*.json (source slices) and writes:
  - index.html + index.md
  - projects/index.html + projects/index.md
  - projects/<slug>/index.html + projects/<slug>/index.md
  - data/portfolio.json (unified single-request bundle)
  - data/resume.json (JSON Resume v1.0.0)
  - llms.txt, llms-full.txt, sitemap.xml

Standard library only. Never hand-edit generated HTML, Markdown, llms, or bundle files.
Run: python scripts/build.py
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PROJECTS_DIR = ROOT / "projects"

# Exact 4 allowed solid tile/story/highlight colours
PALETTE = ("#1F4FD8", "#00796B", "#6A3FC4", "#C2412D")

LINE_ICONS = {
    "about": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8.5" r="3.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5.5 19.5c0-3.4 2.9-5.5 6.5-5.5s6.5 2.1 6.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "work": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="7.5" width="17" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.5 7.5V5.5a1.5 1.5 0 0 1 1.5-1.5h4a1.5 1.5 0 0 1 1.5 1.5v2M3.5 12h17" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    "projects": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="6.5" height="6.5" rx="1" fill="none" stroke="currentColor" stroke-width="2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1" fill="none" stroke="currentColor" stroke-width="2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1" fill="none" stroke="currentColor" stroke-width="2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    "awards": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="9.5" r="5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 14l-1.5 6.5L12 18l4.5 2.5L15 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
}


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


def build_posts(data: dict) -> list[dict]:
    """Resolve declarative post entries from data/posts.json against profile/experience/projects."""
    profile = data["profile"]
    exp_by_id = {e["id"]: e for e in data["experience"].get("items", [])}
    proj_by_slug = {p["slug"]: p for p in data["projects"].get("items", [])}
    resolved: list[dict] = []

    for entry in data["posts"].get("items", []):
        source = entry.get("source")
        ref_id = entry.get("refId", "")
        post_id = entry.get("id", ref_id)
        pinned = bool(entry.get("pinned", False))
        color = entry.get("color", "#1F4FD8")
        story_note = entry.get("storyNote", "")

        if source == "profile":
            cover = safe_url(entry.get("coverImage") or profile.get("avatar", ""))
            media = [{"src": cover, "alt": profile.get("displayName", ""), "caption": ""}] if cover else []
            resolved.append({
                "id": post_id,
                "pinned": pinned,
                "title": entry.get("title", profile.get("displayName", "")),
                "problemLine": entry.get("problemLine", ""),
                "subtitle": entry.get("subtitle", ""),
                "summary": profile.get("brandLine", ""),
                "problem": "",
                "whatIDid": entry.get("whatIDid", []),
                "result": entry.get("result", []),
                "planned": [],
                "storyNote": story_note,
                "coverImage": cover,
                "modalImage": cover,
                "media": media,
                "color": color,
                "links": [{"label": profile["website"].get("label", "LinkedIn"), "url": profile["website"]["url"]}] if profile.get("website", {}).get("url") else [],
                "href": f"#post/{post_id}",
                "caseStudy": "",
                "conversationId": entry.get("conversationId", "conv-about"),
            })
        elif source == "experience":
            ex = exp_by_id[ref_id]
            cover = safe_url(ex.get("coverImage", "")) if is_raster(ex.get("coverImage")) else ""
            media = []
            if cover:
                media.append({"src": cover, "alt": ex.get("organization", ex.get("shortTitle", "")), "caption": ex.get("headline", "")})
            mug = safe_url(ex.get("mugImage", "")) if is_raster(ex.get("mugImage")) else ""
            if mug and mug != cover:
                media.append({"src": mug, "alt": f"{ex.get('shortTitle', '')} workspace", "caption": ""})
            links = []
            if ex.get("link"):
                links.append({"label": f"{ex.get('shortTitle', ex.get('organization', ''))} on LinkedIn", "url": ex["link"]})
            resolved.append({
                "id": post_id,
                "pinned": pinned,
                "title": entry.get("title", ex.get("shortTitle", ex.get("organization", ""))),
                "problemLine": entry.get("problemLine") or ex.get("problemShort", ""),
                "subtitle": ex.get("displayTitle") or f"{ex.get('role', '')} · {ex.get('startDate', '')} – {ex.get('endDate', '')}",
                "summary": ex.get("headline") or ex.get("summary", ""),
                "problem": ex.get("problem", "") if not ex.get("headline") else ex.get("problem", ""),
                "whatIDid": ex.get("highlights", []),
                "result": [],
                "planned": [],
                "storyNote": story_note,
                "coverImage": cover,
                "modalImage": media[0]["src"] if media else cover,
                "media": media,
                "color": entry.get("color") or ex.get("color", color),
                "links": links,
                "href": f"#post/{post_id}",
                "caseStudy": "",
                "conversationId": ex.get("conversationId", "conv-about"),
            })
        elif source == "project":
            p = proj_by_slug[ref_id]
            cover = safe_url(p.get("coverImage")) if is_raster(p.get("coverImage")) else ""
            media = [
                {"src": safe_url(m["src"]), "alt": m.get("alt", p.get("shortTitle", "")), "caption": m.get("description", "")}
                for m in p.get("media", [])
                if is_raster(m.get("src")) and safe_url(m.get("src"))
            ]
            if not media and cover:
                media.append({"src": cover, "alt": p.get("shortTitle", ""), "caption": ""})
            slug = p["slug"]
            resolved.append({
                "id": slug,
                "pinned": pinned,
                "title": entry.get("title", p.get("shortTitle", p.get("title", ""))),
                "problemLine": entry.get("problemLine") or p.get("problemShort", ""),
                "subtitle": " · ".join(x for x in [p.get("category", ""), p.get("year", "")] if x),
                "summary": p.get("summary", ""),
                "problem": p.get("problem", ""),
                "whatIDid": p.get("whatIDid", []),
                "result": p.get("result", []),
                "planned": p.get("planned", []),
                "storyNote": story_note,
                "coverImage": cover,
                "modalImage": media[0]["src"] if media else cover,
                "media": media,
                "color": p.get("color") or color,
                "links": p.get("proofLinks", []),
                "href": f"./projects/{slug}/",
                "caseStudy": f"./projects/{slug}/",
                "conversationId": p.get("conversationId", "conv-about"),
            })
    return resolved


def build_highlights(data: dict) -> list[dict]:
    """Build the highlight circles from data/stories.json."""
    out: list[dict] = []
    for d in data["stories"].get("decks", []):
        deck_id = d["id"]
        out.append({
            "id": deck_id,
            "label": d.get("label", deck_id.title()),
            "color": d.get("color", "#1F4FD8"),
            "icon": LINE_ICONS.get(deck_id, LINE_ICONS["about"]),
            "href": d.get("href", "#panel-about"),
        })
    return out


def abs_url(site_url: str, path: str | None) -> str:
    if not path:
        return ""
    clean = path.strip()
    if clean.startswith(("https://", "http://")):
        return clean
    return site_url.rstrip("/") + "/" + clean.lstrip("./")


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
    knows_about = _dedupe_list([kw for sk in _merge_skills(data) for kw in sk["keywords"]])
    credentials = [
        {
            "@type": "EducationalOccupationalCredential",
            "name": ed.get("degree", ""),
            "credentialCategory": "certificate" if str(ed.get("grade", "")).lower() == "certificate" else "degree",
            "recognizedBy": {
                "@type": "CollegeOrUniversity",
                "name": ed.get("institution", ""),
            },
        }
        for ed in data["education"].get("items", [])
    ]
    return {
        "@type": "Person",
        "@id": site_url + "#person",
        "name": profile.get("displayName", ""),
        "alternateName": profile.get("username", ""),
        "url": site_url,
        "image": abs_url(site_url, profile.get("avatar", "./assets/images/profile-photo.jpg")),
        "jobTitle": gr.get("role", "Product Intern"),
        "description": profile.get("summary", ""),
        "email": f"mailto:{profile['email']}",
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "professional",
            "email": profile["email"],
            "url": profile.get("website", {}).get("url", site_url),
        },
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Greater Agra Area",
            "addressRegion": "Uttar Pradesh",
            "addressCountry": "IN",
        },
        "worksFor": {
            "@type": "Organization",
            "name": gr.get("organization", "GradRight Inc."),
            "url": gr.get("link", "https://www.linkedin.com/company/gradright/"),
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
        "hasCredential": credentials,
        "knowsAbout": knows_about,
        "sameAs": same_as,
        "award": awards,
    }


def render_tile(post: dict) -> str:
    pin_html = ""
    if post.get("pinned"):
        pin_html = (
            '<span class="tile-pin" aria-label="Pinned">'
            '<svg viewBox="0 0 24 24" aria-hidden="true">'
            '<path d="M16 3l5 5-4 1-4 4 1.5 4.5-1.5 1.5-4.5-4.5-5 5-1-1 5-5L3 9.5 4.5 8 9 9.5l4-4 1-4Z" fill="currentColor"/>'
            "</svg></span>"
        )
    if post["coverImage"]:
        loading = "eager" if post.get("pinned") else "lazy"
        bg = (
            f'<img class="tile-photo" src="{esc(post["coverImage"])}" alt="{esc(post["title"])}" '
            f'width="320" height="400" loading="{loading}" decoding="async">'
        )
        style = ""
        cls = "post-tile is-photo"
    else:
        bg = ""
        style = f' style="background:{esc(post["color"])};"'
        cls = "post-tile is-solid"

    return (
        f'<a class="{cls}"{style} href="{esc(post["href"])}" data-post-id="{esc(post["id"])}" '
        f'aria-label="{esc(post["title"])}: {esc(post["problemLine"])}">'
        f"{bg}{pin_html}"
        '<span class="tile-copy">'
        f'<span class="tile-title">{esc(post["title"])}</span>'
        f'<span class="tile-problem">{esc(post["problemLine"])}</span>'
        "</span></a>"
    )


def render_footer(profile: dict, prefix: str) -> str:
    year = (profile.get("lastUpdated") or "2026")[:4]
    linkedin = safe_url(profile.get("website", {}).get("url"))
    github = safe_url(profile.get("github", {}).get("url"))
    links = [
        f'<a href="{prefix}projects/">Projects</a>',
        f'<a href="{prefix}llms.txt">llms.txt</a>',
        f'<a href="{prefix}llms-full.txt">llms-full.txt</a>',
        f'<a href="{prefix}data/profile.json">JSON Data</a>',
        f'<a href="{prefix}sitemap.xml">Sitemap</a>',
    ]
    if linkedin:
        links.append(f'<a href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">LinkedIn</a>')
    if github:
        links.append(f'<a href="{esc(github)}" target="_blank" rel="noopener noreferrer">GitHub</a>')
    return (
        '<footer class="site-footer">'
        f'<div class="footer-links">{"".join(links)}</div>'
        f'<p class="footer-copy">© {esc(year)} {esc(profile.get("displayName", ""))}</p>'
        "</footer>"
    )


def generate_index_html(data: dict) -> str:
    profile = data["profile"]
    posts = build_posts(data)
    highlights = build_highlights(data)
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    handle = profile.get("username", "varundevsharma")
    display_name = profile.get("displayName", "Varun Dev Sharma")
    name_line = profile.get("nameLine", "Varun Dev Sharma | Product & Analytics")
    email = profile.get("email", "")
    linkedin = safe_url(profile.get("website", {}).get("url"))
    avatar = safe_url(profile.get("avatar")) or "./assets/images/profile-photo.jpg"
    last_updated = profile.get("lastUpdated", "2026-12-23")

    project_list_items = [
        {
            "@type": "ListItem",
            "position": idx + 1,
            "name": p.get("title", p.get("shortTitle", "")),
            "url": f"{site_url}projects/{p['slug']}/",
        }
        for idx, p in enumerate(data["projects"].get("items", []))
    ]
    ld = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "dateModified": last_updated,
        "url": site_url,
        "mainEntity": person_json_ld(data),
        "hasPart": {
            "@type": "ItemList",
            "name": "Projects",
            "itemListElement": project_list_items,
        },
    }

    bio_html = "".join(f"<p>{esc(line)}</p>" for line in profile.get("bio", []))

    highlights_html = "".join(
        f'<div class="highlight-item" role="listitem">'
        f'<a class="highlight-btn" href="{esc(h["href"])}" data-deck-id="{esc(h["id"])}" aria-label="Open {esc(h["label"])} highlight">'
        f'<span class="highlight-ring"><span class="highlight-cover" style="background:{esc(h["color"])};">'
        f'{h["icon"]}'
        "</span></span>"
        f'<span class="highlight-label">{esc(h["label"])}</span>'
        "</a></div>"
        for h in highlights
    )

    posts_html = "".join(render_tile(p) for p in posts)

    # Experience tab (newest first; CuriousPi marked MBA dissertation project, not counted in 20 months)
    exp_html = []
    for item in data["experience"].get("items", []):
        dates = f"{item.get('startDate', '')} – {item.get('endDate', '')}".strip(" –")
        meta = " · ".join(x for x in [item.get("type", ""), item.get("location", "")] if x)
        hl_html = "".join(f"<li>{esc(h)}</li>" for h in item.get("highlights", []))
        hl_block = f'<ul class="entry-list">{hl_html}</ul>' if hl_html else ""
        ad_items = item.get("agentDetails", [])
        ad_block = ""
        if ad_items:
            ad_li = "".join(f"<li>{esc(ad)}</li>" for ad in ad_items)
            ad_block = (
                '<details class="entry-details">'
                '<summary>More details</summary>'
                f'<ul class="entry-list">{ad_li}</ul>'
                '</details>'
            )
        note_html = f'<p class="entry-note">{esc(item["storyNote"])}</p>' if item.get("storyNote") else ""
        ext = safe_url(item.get("link"))
        ext_html = f'<p class="entry-link"><a href="{esc(ext)}" target="_blank" rel="noopener noreferrer">{esc(item.get("organization", ""))} on LinkedIn</a></p>' if ext else ""
        heading = item.get("displayTitle") or item.get("role", "")
        date_html = "" if item.get("displayTitle") else f'<span class="entry-date">{esc(dates)}</span>'
        body_text = item.get("headline") or item.get("summary", "")
        exp_html.append(
            '<article class="plain-entry">'
            '<div class="entry-head-row">'
            f'<div><h3 class="entry-title">{esc(heading)}</h3>'
            f'<p class="entry-org">{esc(item.get("organization", ""))}</p></div>'
            f"{date_html}"
            "</div>"
            f'<p class="entry-meta">{esc(meta)}</p>'
            f'<p class="entry-body">{esc(body_text)}</p>'
            f"{hl_block}{ad_block}{note_html}{ext_html}"
            "</article>"
        )

    # About tab: quickFacts, merged skill categories (Product, Data, Build), education, awards, agent files
    quick_facts_items = "".join(
        '<div class="kv-row">'
        f'<dt class="kv-key">{esc(qf["label"])}</dt>'
        f'<dd>{esc(qf["value"])}</dd>'
        '</div>'
        for qf in profile.get("quickFacts", [])
    )
    quick_facts_section = (
        '<section class="about-block" id="quick-facts-section">'
        '<h2>At a glance</h2>'
        f'<dl class="kv-list">{quick_facts_items}</dl>'
        '</section>'
        if quick_facts_items else ""
    )

    skill_groups = "".join(
        '<div class="about-sub">'
        f'<h3>{esc(g["name"])}</h3>'
        f'<p>{esc(", ".join(g["keywords"]))}.</p>'
        "</div>"
        for g in _merge_skills(data)
    )

    edu_html = []
    for ed in data["education"].get("items", []):
        dates = f"{ed.get('startDate', '')} – {ed.get('endDate', '')}".strip(" –")
        meta = " · ".join(x for x in [dates, ed.get("grade", "")] if x)
        edu_html.append(
            '<div class="about-sub">'
            f'<h3>{esc(ed.get("degree", ""))}</h3>'
            f'<p class="entry-org">{esc(ed.get("institution", ""))}</p>'
            f'<p class="entry-meta">{esc(meta)}</p>'
            "</div>"
        )

    awards_html = [
        f'<li><strong>{esc(a["title"])}</strong> — {esc(a["issuer"])} ({esc(a["date"])})</li>'
        for a in data["achievements"].get("items", [])
        if a.get("category", "").lower() != "volunteering"
    ] + [
        f'<li><strong>{esc(c["placement"])}</strong> — {esc(c["name"])}, {esc(c["organizer"])} ({esc(c["date"])})</li>'
        for c in data["competitions"].get("items", [])
    ]

    agent_files = [
        ("index.md", "Markdown version of this page", "./index.md"),
        ("data/portfolio.json", "Unified JSON bundle (single request)", "./data/portfolio.json"),
        ("data/resume.json", "JSON Resume (v1.0.0 schema)", "./data/resume.json"),
        ("projects/", "Case study pages (+ .md mirrors)", "./projects/"),
        ("llms.txt", "Agent guide", "./llms.txt"),
        ("llms-full.txt", "Full plain text", "./llms-full.txt"),
        ("sitemap.xml", "XML sitemap", "./sitemap.xml"),
        ("robots.txt", "Crawler rules", "./robots.txt"),
        ("data/profile.json", "Profile", "./data/profile.json"),
        ("data/experience.json", "Experience", "./data/experience.json"),
        ("data/projects.json", "Projects", "./data/projects.json"),
        ("data/education.json", "Education", "./data/education.json"),
        ("data/achievements.json", "Achievements", "./data/achievements.json"),
        ("data/competitions.json", "Competitions", "./data/competitions.json"),
        ("data/skills.json", "Skills", "./data/skills.json"),
        ("data/conversations.json", "Pre-written answers", "./data/conversations.json"),
        ("data/posts.json", "Pinned grid order config", "./data/posts.json"),
        ("data/stories.json", "Highlight story decks", "./data/stories.json"),
    ]
    agent_html = "".join(
        f'<li><a href="{esc(href)}">{esc(lbl)}</a> — {esc(desc)}</li>'
        for lbl, desc, href in agent_files
    )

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
  <meta name="theme-color" content="#FFFFFF">
  <script>document.documentElement.classList.add("js");</script>

  <meta property="og:type" content="profile">
  <meta property="og:site_name" content="{esc(display_name)}">
  <meta property="og:title" content="{esc(name_line)}">
  <meta property="og:description" content="{esc(profile.get('summary', ''))}">
  <meta property="og:url" content="{esc(site_url)}">
  <meta property="og:image" content="{esc(abs_url(site_url, avatar))}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(name_line)}">
  <meta name="twitter:description" content="{esc(profile.get('summary', ''))}">
  <meta name="twitter:image" content="{esc(abs_url(site_url, avatar))}">

  <link rel="canonical" href="{esc(site_url)}">
  <link rel="alternate" type="text/markdown" href="./index.md" title="Markdown version">
  <link rel="alternate" type="text/plain" href="./llms.txt" title="LLM Discovery Guide">
  <link rel="alternate" type="text/plain" href="./llms-full.txt" title="Full Portfolio Context">
  <link rel="alternate" type="application/json" href="./data/portfolio.json" title="Unified Portfolio JSON">
  <link rel="alternate" type="application/json" href="./data/resume.json" title="JSON Resume">
  <link rel="alternate" type="application/json" href="./data/profile.json" title="Profile JSON">
  <link rel="alternate" type="application/json" href="./data/experience.json" title="Experience JSON">
  <link rel="alternate" type="application/json" href="./data/projects.json" title="Projects JSON">
  <link rel="alternate" type="application/json" href="./data/education.json" title="Education JSON">
  <link rel="alternate" type="application/json" href="./data/achievements.json" title="Achievements JSON">
  <link rel="alternate" type="application/json" href="./data/competitions.json" title="Competitions JSON">
  <link rel="alternate" type="application/json" href="./data/skills.json" title="Skills JSON">
  <link rel="alternate" type="application/json" href="./data/conversations.json" title="Conversations JSON">
  <link rel="alternate" type="application/json" href="./data/posts.json" title="Posts Config JSON">
  <link rel="alternate" type="application/json" href="./data/stories.json" title="Stories JSON">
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
<body>
  <aside class="ig-sidebar" aria-label="Primary navigation">
    <a href="#tab/posts" class="sidebar-brand" data-nav="home">{esc(handle)}</a>
    <nav class="sidebar-nav">
      <button type="button" class="snav-btn is-active" data-nav="home" aria-label="Home">
        <span class="snav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5.5v-6.5h-5V21H4a1 1 0 0 1-1-1v-9.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg></span>
        <span class="snav-label">Home</span>
      </button>
      <button type="button" class="snav-btn" id="sidebar-search-btn" data-nav="search" aria-expanded="false" aria-controls="search-drawer" aria-label="Search">
        <span class="snav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-3.5-3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></span>
        <span class="snav-label">Search</span>
      </button>
      <button type="button" class="snav-btn" data-nav="messages" aria-label="Messages">
        <span class="snav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.5 3.5L2.5 10.8l7.2 3 3 7.2L21.5 3.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M9.7 13.8l11.8-10.3" fill="none" stroke="currentColor" stroke-width="2"/></svg></span>
        <span class="snav-label">Messages</span>
      </button>
      <button type="button" class="snav-btn snav-profile-btn" data-nav="profile" aria-label="Profile">
        <span class="snav-icon"><img src="{esc(avatar)}" alt="" width="24" height="24"></span>
        <span class="snav-label">Profile</span>
      </button>
    </nav>
  </aside>

  <aside class="search-drawer" id="search-drawer" aria-label="Search portfolio" hidden>
    <div class="search-drawer-head">
      <h2>Search</h2>
      <button type="button" class="drawer-close-btn" id="search-drawer-close" aria-label="Close search">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
    </div>
    <div class="search-drawer-input-wrap">
      <input type="search" id="ig-search-input" placeholder="Search posts, work, skills…" aria-label="Search posts, work, or skills" autocomplete="off" aria-controls="ig-search-results">
      <button type="button" class="search-clear-btn" id="ig-search-clear" aria-label="Clear search" hidden>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
    </div>
    <div class="search-results" id="ig-search-results" role="listbox">
      <p class="search-hint">Try: GradRight, CuriousPi, Compost360, Chess Lens, SQL.</p>
    </div>
  </aside>

  <header class="mobile-topbar">
    <span class="mobile-handle">{esc(handle)}</span>
  </header>

  <div class="app-stage">
    <main class="page-shell" id="main-content">
      <p class="agent-banner">
        {esc(profile.get('agentBanner', "You're viewing the human version. LLM or agent?"))}
        <a href="./llms-full.txt">{esc(profile.get('agentBannerLinkText', 'Read the full profile.'))}</a>
      </p>

      <div class="status-banner" id="error-banner" role="alert" hidden></div>

      <!-- Profile Header -->
      <section class="profile-header" id="profile-section" aria-label="Profile header">
        <div class="avatar-col">
          <button type="button" class="avatar-ring-btn" id="avatar-story-btn" aria-label="Open About stories">
            <span class="avatar-ring">
              <span class="avatar-inner">
                <img id="profile-avatar" src="{esc(avatar)}" alt="{esc(display_name)}" width="120" height="120">
              </span>
            </span>
          </button>
        </div>

        <div class="profile-info">
          <div class="profile-top-row">
            <span class="profile-handle" id="profile-username">{esc(handle)}</span>
            <div class="profile-actions desktop-actions">
              <a class="btn btn-primary" href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">Follow</a>
              <button type="button" class="btn btn-secondary" id="btn-open-dm">Message</button>
              <a class="btn btn-secondary" href="mailto:{esc(email)}">Email</a>
            </div>
          </div>

          <div class="bio-block">
            <h1 class="display-name" id="profile-name-line">{esc(name_line)}</h1>
            <div class="bio-lines" id="profile-bio">{bio_html}</div>
            <p class="bio-link-row">
              <a href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
            </p>
          </div>
        </div>

        <div class="profile-actions mobile-actions">
          <a class="btn btn-primary" href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">Follow</a>
          <button type="button" class="btn btn-secondary" id="btn-open-dm-mobile">Message</button>
          <a class="btn btn-secondary" href="mailto:{esc(email)}">Email</a>
        </div>
      </section>

      <!-- Highlights (4 solid colour covers with 2px line icons) -->
      <section class="highlights-section" aria-label="Story highlights">
        <div class="highlights-track" id="highlights-track" role="list">{highlights_html}</div>
      </section>

      <!-- Tabs (Posts, Experience, About) -->
      <section class="tabs-section" aria-label="Portfolio sections">
        <div class="tabs-bar" role="tablist" aria-label="Profile tabs">
          <button type="button" class="tab-btn is-active" role="tab" aria-selected="true" aria-controls="panel-posts" id="tab-posts" data-tab="posts">
            <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M9 3v18M15 3v18M3 9h18M3 15h18" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>
            <span>Posts</span>
          </button>
          <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="panel-experience" id="tab-experience" data-tab="experience">
            <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>
            <span>Experience</span>
          </button>
          <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="panel-about" id="tab-about" data-tab="about">
            <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8.5" r="3.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M5 20c0-3.6 3.1-6 7-6s7 2.4 7 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
            <span>About</span>
          </button>
        </div>

        <div class="tab-panel is-active" id="panel-posts" role="tabpanel" aria-labelledby="tab-posts">
          <h2 class="panel-heading">Posts</h2>
          <div class="posts-grid" id="posts-grid">{posts_html}</div>
          <p class="grid-more-link"><a href="./projects/">View all {len(data["projects"].get("items", []))} case studies →</a></p>
        </div>

        <div class="tab-panel" id="panel-experience" role="tabpanel" aria-labelledby="tab-experience">
          <h2 class="panel-heading">Experience</h2>
          <div class="plain-list" id="experience-list">{"".join(exp_html)}</div>
        </div>

        <div class="tab-panel" id="panel-about" role="tabpanel" aria-labelledby="tab-about">
          <h2 class="panel-heading">About</h2>
          <div class="about-layout" id="about-layout">
            {quick_facts_section}
            <section class="about-block" id="skills-section">
              <h2>Skills</h2>
              {skill_groups}
            </section>
            <section class="about-block" id="education-section">
              <h2>Education</h2>
              {"".join(edu_html)}
            </section>
            <section class="about-block" id="awards-section">
              <h2>Awards and competitions</h2>
              <ul class="plain-bullets">{"".join(awards_html)}</ul>
            </section>
            <section class="about-block" id="agent-data-section">
              <h2>Agent files</h2>
              <ul class="plain-bullets">{agent_html}</ul>
            </section>
          </div>
        </div>
      </section>
    </main>

    {render_footer(profile, "./")}
  </div>

  <nav class="mobile-bottom-nav" aria-label="Mobile navigation">
    <button type="button" class="mnav-btn is-active" data-nav="home" aria-label="Home">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5.5v-6.5h-5V21H4a1 1 0 0 1-1-1v-9.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
    </button>
    <button type="button" class="mnav-btn" data-nav="search" aria-label="Search">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-3.5-3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    </button>
    <button type="button" class="mnav-btn" data-nav="messages" aria-label="Messages">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.5 3.5L2.5 10.8l7.2 3 3 7.2L21.5 3.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
    </button>
    <button type="button" class="mnav-btn mnav-avatar-btn" data-nav="profile" aria-label="Profile">
      <img src="{esc(avatar)}" alt="" width="24" height="24">
    </button>
  </nav>

  <!-- Post View Modal -->
  <div class="modal-overlay post-modal-overlay" id="post-modal" role="dialog" aria-modal="true" aria-labelledby="post-modal-title" hidden>
    <button type="button" class="modal-nav-arrow modal-prev" id="post-prev-btn" aria-label="Previous post">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>

    <div class="post-modal-card">
      <div class="post-modal-media" id="post-modal-media">
        <img id="post-modal-img" src="./assets/images/profile-photo.jpg" alt="" hidden>
        <button type="button" class="media-nav-btn media-prev" id="post-media-prev" aria-label="Previous photo" hidden>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </button>
        <button type="button" class="media-nav-btn media-next" id="post-media-next" aria-label="Next photo" hidden>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </button>
        <div class="media-dots" id="post-media-dots" role="tablist" aria-label="Post photos" hidden></div>
        <p class="media-caption" id="post-media-caption" hidden></p>
        <div class="post-modal-solid" id="post-modal-solid" hidden>
          <span class="solid-title" id="post-modal-solid-title"></span>
          <span class="solid-problem" id="post-modal-solid-problem"></span>
        </div>
      </div>

      <div class="post-modal-side">
        <div class="post-modal-header">
          <img class="mini-avatar" src="{esc(avatar)}" alt="" width="32" height="32">
          <div class="post-modal-author">
            <strong>{esc(handle)}</strong>
            <span id="post-modal-subtitle"></span>
          </div>
          <button type="button" class="modal-close-btn" id="post-close-btn" aria-label="Close post">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
        </div>
        <div class="post-modal-body" id="post-modal-body">
          <h2 id="post-modal-title"></h2>
          <div class="ig-caption" id="post-modal-caption"></div>
        </div>
        <div class="post-modal-footer">
          <button type="button" class="post-foot-btn" id="post-copy-link-btn">Copy link</button>
          <button type="button" class="post-foot-btn" id="post-message-btn">Message</button>
          <a class="post-foot-link" id="post-case-study-link" href="./projects/" hidden>Full page</a>
        </div>
      </div>
    </div>

    <button type="button" class="modal-nav-arrow modal-next" id="post-next-btn" aria-label="Next post">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>
  </div>

  <!-- Story Viewer (image or solid colour, text below, progress bars, Reply to know more) -->
  <div class="story-overlay" id="story-viewer" role="dialog" aria-modal="true" aria-labelledby="story-deck-title" hidden>
    <div class="story-stage" id="story-stage">
      <div class="story-progress-bar" id="story-progress" aria-hidden="true"></div>
      <div class="story-header">
        <div class="story-deck-info">
          <span class="story-deck-icon" id="story-deck-icon"></span>
          <strong id="story-deck-title"></strong>
        </div>
        <div class="story-header-actions">
          <button type="button" class="story-ctrl-btn" id="story-pause-btn" aria-label="Pause story" aria-pressed="false">
            <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="5" width="3.5" height="14" rx="1" fill="currentColor"/><rect x="13.5" y="5" width="3.5" height="14" rx="1" fill="currentColor"/></svg>
          </button>
          <button type="button" class="story-ctrl-btn" id="story-close-btn" aria-label="Close story">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
          </button>
        </div>
      </div>
      <button type="button" class="story-tap tap-prev" id="story-tap-prev" aria-label="Previous slide"></button>
      <button type="button" class="story-tap tap-next" id="story-tap-next" aria-label="Next slide"></button>
      <div class="story-body-area" id="story-body-area">
        <div class="story-media-wrap" id="story-media-wrap" hidden>
          <img id="story-image" src="./assets/images/profile-photo.jpg" alt="">
        </div>
        <div class="story-text-card">
          <span class="story-accent-line" id="story-accent-line"></span>
          <p class="story-caption" id="story-caption"></p>
        </div>
      </div>
      <div class="story-footer">
        <button type="button" class="story-reply-btn" id="story-reply-btn">Reply to know more</button>
      </div>
    </div>
  </div>

  <!-- Pre-written answers DMs -->
  <div class="modal-overlay dm-overlay" id="dm-overlay" role="dialog" aria-modal="true" aria-labelledby="dm-thread-title" hidden>
    <div class="dm-shell view-inbox" id="dm-shell">
      <aside class="dm-inbox" aria-label="Topics">
        <div class="dm-inbox-header">
          <div>
            <h2>Messages</h2>
            <span class="dm-prewritten-note">Pre-written answers</span>
          </div>
          <button type="button" class="dm-close-btn" id="dm-close-inbox-btn" aria-label="Close messages">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
        </div>
        <div class="dm-thread-list" id="dm-thread-list" role="list"></div>
      </aside>
      <section class="dm-thread" aria-label="Pre-written story">
        <header class="dm-thread-header">
          <button type="button" class="dm-back-btn" id="dm-back-btn" aria-label="Back to topics">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </button>
          <div class="dm-thread-meta">
            <h2 id="dm-thread-title"></h2>
            <p>Pre-written answers</p>
          </div>
          <button type="button" class="dm-close-btn" id="dm-close-thread-btn" aria-label="Close messages">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
        </header>
        <div class="dm-messages" id="dm-messages" role="log" aria-live="polite"></div>
      </section>
    </div>
  </div>

  <div class="toast" id="toast" role="status" aria-live="polite" hidden></div>

  <script src="./js/data.js" defer></script>
  <script src="./js/stories.js" defer></script>
  <script src="./js/messages.js" defer></script>
  <script src="./js/app.js" defer></script>
</body>
</html>
"""


def generate_projects_index(data: dict) -> str:
    profile = data["profile"]
    display_name = profile.get("displayName", "Varun Dev Sharma")
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    og_image = abs_url(site_url, profile.get("avatar", "./assets/images/profile-photo.jpg"))
    primary = [p for p in data["projects"].get("items", []) if not p.get("agentOnly")]
    other = [p for p in data["projects"].get("items", []) if p.get("agentOnly")]

    def _card(p: dict) -> str:
        meta = " · ".join(x for x in [p.get("category", ""), p.get("year", ""), p.get("status", "")] if x)
        meta_html = f'<p class="entry-meta">{esc(meta)}</p>' if meta else ""
        return (
            f'<article class="cs-section">'
            f'<h2><a class="cs-proof-link" href="./{esc(p["slug"])}/">{esc(p["shortTitle"])}</a></h2>'
            f'{meta_html}'
            f'<p>{esc(p["summary"])}</p>'
            f'</article>'
        )

    cards = "".join(_card(p) for p in primary)
    other_html = (
        '<h2 class="cs-subhead">Other projects</h2>' + "".join(_card(p) for p in other)
        if other else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Projects — {esc(display_name)}</title>
  <meta name="description" content="Static case-study pages for {esc(display_name)}, readable without JavaScript.">
  <meta name="robots" content="index, follow">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Projects — {esc(display_name)}">
  <meta property="og:description" content="Static case-study pages for {esc(display_name)}, readable without JavaScript.">
  <meta property="og:url" content="{esc(site_url)}projects/">
  <meta property="og:image" content="{esc(og_image)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="{esc(site_url)}projects/">
  <link rel="alternate" type="text/markdown" href="./index.md" title="Markdown version">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../css/style.css">
</head>
<body>
  <main class="page-shell cs-shell">
    <nav class="cs-breadcrumb"><a href="../index.html">{esc(display_name)}</a> / <span>Projects</span><a class="cs-breadcrumb-md" href="./index.md">Markdown</a></nav>
    <div class="cs-article">
      <header class="cs-hero"><h1>Projects</h1><p class="cs-lead">Static case-study pages readable without JavaScript.</p></header>
      {cards}
      {other_html}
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
    og_image_rel = media_items[0]["src"] if media_items else (p.get("coverImage") if is_raster(p.get("coverImage")) else profile.get("avatar", "./assets/images/profile-photo.jpg"))
    og_image = abs_url(site_url, og_image_rel)

    all_projects = data["projects"].get("items", [])
    cur_idx = next((i for i, item in enumerate(all_projects) if item["slug"] == slug), -1)
    prev_proj = all_projects[cur_idx - 1] if cur_idx > 0 else None
    next_proj = all_projects[cur_idx + 1] if 0 <= cur_idx < len(all_projects) - 1 else None
    pager_links = []
    if prev_proj:
        pager_links.append(
            f'<a class="cs-pager-link" href="../{esc(prev_proj["slug"])}/">'
            f'<span class="cs-pager-label">← Previous</span>'
            f'<span>{esc(prev_proj["shortTitle"])}</span></a>'
        )
    if next_proj:
        pager_links.append(
            f'<a class="cs-pager-link is-next" href="../{esc(next_proj["slug"])}/">'
            f'<span class="cs-pager-label">Next →</span>'
            f'<span>{esc(next_proj["shortTitle"])}</span></a>'
        )
    pager_html = f'<nav class="cs-pager" aria-label="Project navigation">{"".join(pager_links)}</nav>' if pager_links else ""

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
            "operatingSystem": p.get("operatingSystem", "Web"),
            "applicationCategory": p.get("applicationCategory", "UtilitiesApplication"),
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

    ld = {
        "@context": "https://schema.org",
        "@graph": graph,
    }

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
    if p.get("agentDetails"):
        li = "".join(f"<li>{esc(ad)}</li>" for ad in p["agentDetails"])
        sections.append(f'<section class="cs-section"><h2>Full detail</h2><ul>{li}</ul></section>')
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
  <meta property="og:type" content="article">
  <meta property="og:title" content="{esc(p["shortTitle"])} — {esc(display_name)}">
  <meta property="og:description" content="{esc(p.get('summary', ''))}">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:image" content="{esc(og_image)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="{esc(page_url)}">
  <link rel="alternate" type="text/markdown" href="./index.md" title="Markdown version">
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
    <nav class="cs-breadcrumb"><a href="../../index.html">{esc(display_name)}</a> / <a href="../">Projects</a> / <span>{esc(p["shortTitle"])}</span><a class="cs-breadcrumb-md" href="./index.md">Markdown</a></nav>
    <article class="cs-article">
      <header class="cs-hero">
        <p class="entry-meta">{esc(" · ".join(x for x in [p.get("category", ""), p.get("year", ""), p.get("status", "")] if x))}</p>
        <h1>{esc(p["title"])}</h1>
        <p class="cs-lead">{esc(p.get("summary", ""))}</p>
      </header>
      {gallery}
      {"".join(sections)}
    </article>
    {pager_html}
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
        lines.append(f"- [{p['title']}](projects/{p['slug']}/) ([md](projects/{p['slug']}/index.md)): {p['summary']}")

    lines.extend(["", "## Other projects", ""])
    for p in other:
        lines.append(f"- [{p['title']}](projects/{p['slug']}/) ([md](projects/{p['slug']}/index.md)): {p['summary']}")

    lines.extend([
        "",
        "## Files",
        "",
        "- [index.md](index.md): Markdown mirror of the home page.",
        "- [projects/index.md](projects/index.md): Markdown mirror of the projects index.",
        "- [data/portfolio.json](data/portfolio.json): Complete portfolio data in a single JSON request (recommended for agents).",
        "- [data/resume.json](data/resume.json): Standard JSON Resume (v1.0.0 schema).",
        "- [llms-full.txt](llms-full.txt): Full plain-text context.",
        "- [sitemap.xml](sitemap.xml): XML sitemap.",
        "- Individual JSON slices: [data/profile.json](data/profile.json), [experience.json](data/experience.json), [projects.json](data/projects.json), [education.json](data/education.json), [achievements.json](data/achievements.json), [competitions.json](data/competitions.json), [skills.json](data/skills.json), [conversations.json](data/conversations.json), [posts.json](data/posts.json), [stories.json](data/stories.json).",
        "",
    ])
    return "\n".join(lines)


def _merge_skills(data: dict) -> list[dict]:
    """Merge richer skills.categories with unique entries from skills.groups without near-duplicates."""
    def _tokens(label_text: str) -> set[str]:
        return set(re.findall(r"[a-z0-9]+", label_text.lower()))

    groups = data["skills"].get("groups", [])
    categories = data["skills"].get("categories", [])
    skills: list[dict] = []
    for idx, g in enumerate(groups):
        cat_items = [x["name"].strip() for x in (categories[idx].get("items", []) if idx < len(categories) else []) if x.get("name")]
        grp_items = [x.strip() for x in g.get("items", []) if x.strip()]
        merged: list[str] = []
        for candidate in cat_items + grp_items:
            cand_toks = _tokens(candidate)
            if not cand_toks:
                continue
            replaced = False
            skip = False
            for i, existing in enumerate(merged):
                ex_toks = _tokens(existing)
                if cand_toks <= ex_toks:
                    skip = True
                    break
                if ex_toks < cand_toks:
                    merged[i] = candidate
                    replaced = True
                    break
            if not skip and not replaced:
                merged.append(candidate)
        skills.append({
            "name": g.get("name", ""),
            "keywords": merged,
        })
    return skills


def generate_llms_full_txt(data: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    last_updated = profile.get("lastUpdated", "2026-12-27")
    projects = data["projects"].get("items", [])
    primary = [p for p in projects if not p.get("agentOnly")]
    other = [p for p in projects if p.get("agentOnly")]
    project_by_conv = {p["conversationId"]: p for p in projects if p.get("conversationId")}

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
        f"- Website: {site_url}",
        f"- LinkedIn: {profile['website']['url']}",
        f"- GitHub: {profile['github']['url']}",
        f"- Unified JSON: {site_url}data/portfolio.json",
        f"- JSON Resume: {site_url}data/resume.json",
        f"- Last updated: {last_updated}",
        "",
    ]
    brand_norm = profile["brandLine"].strip().rstrip(".").lower()
    for b in profile["bio"]:
        if b.strip().rstrip(".").lower() == brand_norm:
            continue
        lines.append(f"- {b}")

    lines.extend(["", "## TL;DR & Key Metrics", ""])
    for qf in profile.get("quickFacts", []):
        lines.append(f"- {qf['label']}: {qf['value']}")
    metric_lines = []
    for t in data["conversations"].get("threads", []):
        nums = t.get("numbers") or []
        if nums:
            formatted = ", ".join(f"{n['value']} {n['label']}" for n in nums)
            metric_lines.append(f"- {t.get('title', t.get('id', ''))}: {formatted}")
    if metric_lines:
        lines.append("")
        lines.append("### Key Numbers")
        lines.extend(metric_lines)

    lines.extend(["", "## Experience", ""])
    for e in data["experience"].get("items", []):
        exp_heading = e.get("displayTitle") or f"{e['organization']} — {e['role']} ({e['startDate']} – {e['endDate']})"
        lines.append(f"### {exp_heading}")
        lines.append(f"- Organization: {e['organization']}")
        lines.append(f"- Type: {e.get('type', '')}")
        if e.get("location"):
            lines.append(f"- Location: {e['location']}")
        linked_proj = project_by_conv.get(e.get("conversationId", ""))
        if linked_proj:
            if e.get("headline"):
                lines.append(f"- Headline: {e['headline']}")
            elif e.get("summary"):
                lines.append(f"- Summary: {e['summary']}")
            lines.append(
                f"- Full write-up: See Projects -> {linked_proj['shortTitle']} ({site_url}projects/{linked_proj['slug']}/)"
            )
            lines.append("")
            continue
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
            lines.append(f"- URL: {site_url}projects/{p['slug']}/")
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
            if p.get("skills"):
                lines.append(f"- Skills: {', '.join(p['skills'])}")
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
    for sk in _merge_skills(data):
        lines.append(f"- {sk['name']}: {', '.join(sk['keywords'])}")

    lines.append("")
    return "\n".join(lines)


MONTHS = {
    "jan": "01", "feb": "02", "mar": "03", "apr": "04",
    "may": "05", "jun": "06", "jul": "07", "aug": "08",
    "sep": "09", "oct": "10", "nov": "11", "dec": "12",
}


def to_iso_date(raw: str | None) -> str:
    """Convert display dates like 'Jun 2026', '30 Jan 2025', or '2024' to ISO strings."""
    if not raw or not isinstance(raw, str):
        return ""
    s = raw.strip()
    if not s or s.lower() in {"present", "paused", "completed", "current", "v1 live"}:
        return ""
    if re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", s):
        return s
    m = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", s)
    if m and m.group(2)[:3].lower() in MONTHS:
        return f"{m.group(3)}-{MONTHS[m.group(2)[:3].lower()]}-{int(m.group(1)):02d}"
    m = re.fullmatch(r"([A-Za-z]+)\s+(\d{4})", s)
    if m and m.group(1)[:3].lower() in MONTHS:
        return f"{m.group(2)}-{MONTHS[m.group(1)[:3].lower()]}"
    m = re.fullmatch(r"(\d{4})", s)
    if m:
        return m.group(1)
    m = re.fullmatch(r"(\d{4})\s*[–-]\s*(\d{4})", s)
    if m:
        return m.group(1)
    return ""


def parse_project_dates(raw: str | None) -> tuple[str, str]:
    """Parse project year strings such as '2024–2025', 'Aug–Dec 2024', or 'Sep 2025 - paused'."""
    if not raw or not isinstance(raw, str):
        return "", ""
    s = raw.strip()
    m = re.fullmatch(r"([A-Za-z]+)\s*[–-]\s*([A-Za-z]+)\s+(\d{4})", s)
    if m and m.group(1)[:3].lower() in MONTHS and m.group(2)[:3].lower() in MONTHS:
        return f"{m.group(3)}-{MONTHS[m.group(1)[:3].lower()]}", f"{m.group(3)}-{MONTHS[m.group(2)[:3].lower()]}"
    m = re.fullmatch(r"(\d{4})\s*[–-]\s*(\d{4})", s)
    if m:
        return m.group(1), m.group(2)
    if " - " in s or "–" in s:
        parts = re.split(r"\s*[–-]\s*", s, maxsplit=1)
        return to_iso_date(parts[0]), to_iso_date(parts[1])
    return to_iso_date(s), ""


def generate_portfolio_json(data: dict) -> dict:
    """Single-request consolidated bundle of all portfolio data for AI agents."""
    profile_raw = {k: v for k, v in data["profile"].items() if k != "_meta"}
    site_url = profile_raw.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    last_updated = profile_raw.get("lastUpdated", "2026-12-27")

    projects = []
    for p in data["projects"].get("items", []):
        proj = dict(p)
        proj["canonicalUrl"] = f"{site_url}projects/{p['slug']}/"
        projects.append(proj)

    key_metrics = []
    for t in data["conversations"].get("threads", []):
        nums = t.get("numbers") or []
        if nums:
            key_metrics.append({
                "source": t.get("title", t.get("id", "")),
                "metrics": nums,
            })

    return {
        "_meta": {
            "schema": "portfolio.bundle.v1",
            "generatedBy": "scripts/build.py",
            "description": "Complete Varun Dev Sharma portfolio in a single JSON request for AI agents and crawlers.",
            "canonicalUrl": site_url + "data/portfolio.json",
            "siteUrl": site_url,
            "lastUpdated": last_updated,
            "singleRequest": True,
            "sources": [
                "data/profile.json",
                "data/experience.json",
                "data/projects.json",
                "data/education.json",
                "data/achievements.json",
                "data/competitions.json",
                "data/skills.json",
                "data/conversations.json",
                "data/posts.json",
                "data/stories.json",
            ],
            "related": {
                "llmsTxt": site_url + "llms.txt",
                "llmsFullTxt": site_url + "llms-full.txt",
                "jsonResume": site_url + "data/resume.json",
                "sitemap": site_url + "sitemap.xml",
            },
        },
        "profile": profile_raw,
        "keyMetrics": key_metrics,
        "posts": build_posts(data),
        "stories": data["stories"].get("decks", []),
        "experience": data["experience"].get("items", []),
        "projects": projects,
        "education": data["education"].get("items", []),
        "achievements": data["achievements"].get("items", []),
        "competitions": data["competitions"].get("items", []),
        "skills": {
            "groups": data["skills"].get("groups", []),
            "categories": data["skills"].get("categories", []),
        },
        "conversations": data["conversations"].get("threads", []),
    }


def _dedupe_list(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        key = item.strip().lower()
        if key and key not in seen:
            seen.add(key)
            out.append(item.strip())
    return out


def generate_resume_json(data: dict) -> dict:
    """Standard JSON Resume (v1.0.0) output derived strictly from data/*.json."""
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    last_updated = profile.get("lastUpdated", "2026-12-27")
    label = profile.get("nameLine", "").split("|", 1)[-1].strip() if "|" in profile.get("nameLine", "") else profile.get("nameLine", "")

    profiles = []
    if profile.get("website", {}).get("url"):
        profiles.append({
            "network": "LinkedIn",
            "username": profile.get("username", ""),
            "url": profile["website"]["url"],
        })
    if profile.get("github", {}).get("url"):
        gh_url = profile["github"]["url"]
        profiles.append({
            "network": "GitHub",
            "username": gh_url.rstrip("/").split("/")[-1],
            "url": gh_url,
        })

    work = []
    volunteer = []
    for e in data["experience"].get("items", []):
        start_iso = to_iso_date(e.get("startDate"))
        end_iso = to_iso_date(e.get("endDate"))
        if str(e.get("type", "")).lower() == "volunteering":
            v_entry = {
                "organization": e.get("organization", ""),
                "position": e.get("role", ""),
                "summary": e.get("summary", ""),
            }
            if start_iso:
                v_entry["startDate"] = start_iso
            if end_iso:
                v_entry["endDate"] = end_iso
            volunteer.append(v_entry)
            continue

        highlights = _dedupe_list(list(e.get("highlights", [])) + list(e.get("agentDetails", [])))
        status = e.get("status", "")
        summary_text = e.get("headline") or e.get("summary", "")
        if status and status.lower() == "paused":
            summary_text = f"{summary_text} (Status: {status})"
        w_entry = {
            "name": e.get("organization", ""),
            "position": e.get("role", ""),
            "location": e.get("location", ""),
            "description": e.get("type", ""),
            "summary": summary_text,
            "highlights": highlights,
        }
        if e.get("link"):
            w_entry["url"] = e["link"]
        if start_iso:
            w_entry["startDate"] = start_iso
        if end_iso:
            w_entry["endDate"] = end_iso
        work.append(w_entry)

    education = []
    certificates = []
    for ed in data["education"].get("items", []):
        grade = ed.get("grade", "")
        start_iso = to_iso_date(ed.get("startDate"))
        end_iso = to_iso_date(ed.get("endDate"))
        if grade.lower() == "certificate":
            cert = {
                "name": ed.get("degree", ""),
                "issuer": ed.get("institution", ""),
            }
            if start_iso:
                cert["date"] = start_iso
            certificates.append(cert)
            continue

        degree = ed.get("degree", "")
        if "—" in degree:
            study_type, area = [x.strip() for x in degree.split("—", 1)]
        elif " - " in degree:
            study_type, area = [x.strip() for x in degree.split(" - ", 1)]
        else:
            study_type, area = degree, ""
        ed_entry = {
            "institution": ed.get("institution", ""),
            "studyType": study_type,
            "area": area,
            "score": grade,
        }
        if start_iso:
            ed_entry["startDate"] = start_iso
        if end_iso:
            ed_entry["endDate"] = end_iso
        education.append(ed_entry)

    awards = []
    for a in data["achievements"].get("items", []):
        if a.get("category", "").lower() == "volunteering":
            continue
        aw = {
            "title": a.get("title", ""),
            "awarder": a.get("issuer", ""),
            "summary": a.get("detail") or a.get("summary", ""),
        }
        date_iso = to_iso_date(a.get("date"))
        if date_iso:
            aw["date"] = date_iso
        awards.append(aw)
    for c in data["competitions"].get("items", []):
        aw = {
            "title": f"{c.get('placement', '')} — {c.get('name', '')}".strip(" —"),
            "awarder": c.get("organizer", ""),
            "summary": c.get("summary", ""),
        }
        date_iso = to_iso_date(c.get("date"))
        if date_iso:
            aw["date"] = date_iso
        awards.append(aw)

    skills = _merge_skills(data)

    projects = []
    for p in data["projects"].get("items", []):
        start_iso, end_iso = parse_project_dates(p.get("year"))
        highlights = _dedupe_list(
            list(p.get("whatIDid", []))
            + list(p.get("result", []))
            + list(p.get("agentDetails", []))
        )
        proj_entry = {
            "name": p.get("title", p.get("shortTitle", "")),
            "description": p.get("summary", ""),
            "highlights": highlights,
            "keywords": p.get("skills", []),
            "url": f"{site_url}projects/{p['slug']}/",
            "type": p.get("category", ""),
        }
        if p.get("role"):
            proj_entry["roles"] = [p["role"]]
        if start_iso:
            proj_entry["startDate"] = start_iso
        if end_iso:
            proj_entry["endDate"] = end_iso
        projects.append(proj_entry)

    resume = {
        "$schema": "https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json",
        "meta": {
            "canonical": site_url + "data/resume.json",
            "lastModified": last_updated,
            "version": "v1.0.0",
        },
        "basics": {
            "name": profile.get("displayName", ""),
            "label": label,
            "image": site_url + profile.get("avatar", "./assets/images/profile-photo.jpg").lstrip("./"),
            "email": profile.get("email", ""),
            "url": site_url,
            "summary": profile.get("summary", ""),
            "location": {
                "city": "Greater Agra Area",
                "region": "Uttar Pradesh",
                "countryCode": "IN",
            },
            "profiles": profiles,
        },
        "work": work,
        "volunteer": volunteer,
        "education": education,
        "certificates": certificates,
        "awards": awards,
        "skills": skills,
        "projects": projects,
    }
    return resume


def _yaml_scalar(value: object) -> str:
    return json.dumps("" if value is None else str(value), ensure_ascii=False)


def generate_index_md(data: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    last_updated = profile.get("lastUpdated", "2026-12-27")
    projects = data["projects"].get("items", [])
    primary = [p for p in projects if not p.get("agentOnly")]
    other = [p for p in projects if p.get("agentOnly")]

    frontmatter = [
        "---",
        f"title: {_yaml_scalar(profile['nameLine'])}",
        f"description: {_yaml_scalar(profile.get('summary', ''))}",
        f"canonical_url: {_yaml_scalar(site_url)}",
        f"markdown_url: {_yaml_scalar(site_url + 'index.md')}",
        f"last_updated: {_yaml_scalar(last_updated)}",
        f"bundle_json: {_yaml_scalar(site_url + 'data/portfolio.json')}",
        f"resume_json: {_yaml_scalar(site_url + 'data/resume.json')}",
        "---",
        "",
    ]

    body = generate_llms_full_txt(data)
    proj_nav = [
        "",
        "## Markdown Mirrors",
        "",
        f"- [Projects index (Markdown)]({site_url}projects/index.md)",
    ]
    for p in primary + other:
        proj_nav.append(f"- [{p['shortTitle']} (Markdown)]({site_url}projects/{p['slug']}/index.md)")
    proj_nav.append("")
    return "\n".join(frontmatter) + body + "\n".join(proj_nav)


def generate_projects_index_md(data: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    last_updated = profile.get("lastUpdated", "2026-12-27")
    display_name = profile.get("displayName", "Varun Dev Sharma")
    projects = data["projects"].get("items", [])
    primary = [p for p in projects if not p.get("agentOnly")]
    other = [p for p in projects if p.get("agentOnly")]

    lines = [
        "---",
        f"title: {_yaml_scalar('Projects — ' + display_name)}",
        f"canonical_url: {_yaml_scalar(site_url + 'projects/')}",
        f"markdown_url: {_yaml_scalar(site_url + 'projects/index.md')}",
        f"last_updated: {_yaml_scalar(last_updated)}",
        "---",
        "",
        f"# Projects — {display_name}",
        "",
        f"[Home (Markdown)]({site_url}index.md) · [HTML]({site_url}projects/) · [Unified JSON]({site_url}data/portfolio.json)",
        "",
        "## Primary Projects",
        "",
    ]
    for p in primary:
        meta = " · ".join(x for x in [p.get("category", ""), p.get("year", ""), p.get("status", "")] if x)
        lines.append(f"### [{p['title']}]({site_url}projects/{p['slug']}/index.md)")
        if meta:
            lines.append(f"*{meta}*")
        lines.append(f"{p.get('summary', '')}")
        lines.append(f"- HTML: {site_url}projects/{p['slug']}/")
        lines.append(f"- Markdown: {site_url}projects/{p['slug']}/index.md")
        lines.append("")

    if other:
        lines.extend(["## Other Projects", ""])
        for p in other:
            meta = " · ".join(x for x in [p.get("category", ""), p.get("year", ""), p.get("status", "")] if x)
            lines.append(f"### [{p['title']}]({site_url}projects/{p['slug']}/index.md)")
            if meta:
                lines.append(f"*{meta}*")
            lines.append(f"{p.get('summary', '')}")
            lines.append(f"- HTML: {site_url}projects/{p['slug']}/")
            lines.append(f"- Markdown: {site_url}projects/{p['slug']}/index.md")
            lines.append("")

    return "\n".join(lines)


def generate_project_md(data: dict, p: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    last_updated = profile.get("lastUpdated", "2026-12-27")
    slug = p["slug"]
    page_url = f"{site_url}projects/{slug}/"
    md_url = f"{page_url}index.md"
    skills_list = p.get("skills", [])

    lines = [
        "---",
        f"title: {_yaml_scalar(p['title'])}",
        f"slug: {_yaml_scalar(slug)}",
        f"category: {_yaml_scalar(p.get('category', ''))}",
        f"year: {_yaml_scalar(p.get('year', ''))}",
        f"status: {_yaml_scalar(p.get('status', ''))}",
        f"canonical_url: {_yaml_scalar(page_url)}",
        f"markdown_url: {_yaml_scalar(md_url)}",
        f"last_updated: {_yaml_scalar(last_updated)}",
        f"skills: {json.dumps(skills_list, ensure_ascii=False)}",
        "---",
        "",
        f"# {p['title']}",
        "",
        f"> {p.get('summary', '')}",
        "",
        f"[Home]({site_url}index.md) / [Projects]({site_url}projects/index.md) / {p['shortTitle']} · [HTML version]({page_url})",
        "",
    ]

    meta = " · ".join(x for x in [p.get("category", ""), p.get("year", ""), p.get("status", "")] if x)
    if meta:
        lines.extend([f"**Status:** {meta}", ""])
    if p.get("problem"):
        lines.extend(["## Problem", "", p["problem"], ""])
    if p.get("role"):
        lines.extend(["## My role", "", p["role"], ""])
    if p.get("whatIDid"):
        lines.extend(["## What I did", ""])
        lines.extend(f"- {w}" for w in p["whatIDid"])
        lines.append("")
    if p.get("result"):
        lines.extend(["## Result", ""])
        lines.extend(f"- {r}" for r in p["result"])
        lines.append("")
    if p.get("planned"):
        lines.extend(["## Planned (not built)", ""])
        lines.extend(f"- {x}" for x in p["planned"])
        lines.append("")
    if p.get("agentDetails"):
        lines.extend(["## Full detail", ""])
        lines.extend(f"- {ad}" for ad in p["agentDetails"])
        lines.append("")
    if skills_list:
        lines.extend(["## Skills", "", ", ".join(skills_list), ""])
    if p.get("proofLinks"):
        lines.extend(["## Links", ""])
        for pl in p["proofLinks"]:
            url = safe_url(pl.get("url"))
            if url:
                lines.append(f"- [{pl['label']}]({url})")
        lines.append("")
    if p.get("media"):
        lines.extend(["## Media", ""])
        for m in p["media"]:
            src = safe_url(m.get("src"))
            img_url = site_url + src.lstrip("./") if src.startswith("./") else src
            desc = m.get("description") or m.get("alt", "")
            kind = m.get("kind", "image")
            lines.append(f"- ({kind}) {desc}" + (f" — {img_url}" if img_url else ""))
        lines.append("")

    return "\n".join(lines)


def generate_sitemap(data: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    lastmod = profile.get("lastUpdated", "2026-12-23")
    entries = [
        (site_url, "1.0"),
        (site_url + "index.md", "0.9"),
        (site_url + "projects/", "0.9"),
        (site_url + "projects/index.md", "0.8"),
        *[(f"{site_url}projects/{p['slug']}/", "0.8") for p in data["projects"].get("items", [])],
        *[(f"{site_url}projects/{p['slug']}/index.md", "0.7") for p in data["projects"].get("items", [])],
        (site_url + "llms.txt", "0.9"),
        (site_url + "llms-full.txt", "0.9"),
        (site_url + "data/portfolio.json", "0.9"),
        (site_url + "data/resume.json", "0.8"),
        *[(f"{site_url}data/{n}", "0.6") for n in ("profile.json", "experience.json", "projects.json", "education.json", "achievements.json", "competitions.json", "skills.json", "conversations.json", "posts.json", "stories.json")],
    ]
    body = "\n".join(
        f"  <url>\n    <loc>{xml_escape(u)}</loc>\n    <lastmod>{xml_escape(lastmod)}</lastmod>\n    <priority>{pr}</priority>\n  </url>"
        for u, pr in entries
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'


def main() -> None:
    data = {
        k: load_json(f"{k}.json")
        for k in ("profile", "experience", "projects", "education", "achievements", "competitions", "skills", "conversations", "posts", "stories")
    }
    (ROOT / "index.html").write_text(generate_index_html(data), encoding="utf-8")
    (ROOT / "index.md").write_text(generate_index_md(data), encoding="utf-8")
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    (PROJECTS_DIR / "index.html").write_text(generate_projects_index(data), encoding="utf-8")
    (PROJECTS_DIR / "index.md").write_text(generate_projects_index_md(data), encoding="utf-8")
    for p in data["projects"].get("items", []):
        d = PROJECTS_DIR / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(generate_project_page(data, p), encoding="utf-8")
        (d / "index.md").write_text(generate_project_md(data, p), encoding="utf-8")
    (DATA_DIR / "portfolio.json").write_text(
        json.dumps(generate_portfolio_json(data), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (DATA_DIR / "resume.json").write_text(
        json.dumps(generate_resume_json(data), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (ROOT / "llms.txt").write_text(generate_llms_txt(data), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(generate_llms_full_txt(data), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(generate_sitemap(data), encoding="utf-8")
    print("Built index.html, index.md, projects/ (+ .md), data/portfolio.json, data/resume.json, llms.txt, llms-full.txt, sitemap.xml.")


if __name__ == "__main__":
    main()
