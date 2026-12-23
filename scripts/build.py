#!/usr/bin/env python3
"""Generate static HTML pages, llms.txt, llms-full.txt, and sitemap.xml
from the single source of truth in data/*.json.

Standard library only. Run locally before pushing to GitHub Pages:
    python scripts/build.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PROJECTS_DIR = ROOT / "projects"

ALLOWED_THEMES = {"coral", "cobalt", "mint", "tangerine", "lilac", "sunshine"}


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
    if clean.startswith(("https://", "http://", "mailto:", "#", "../")):
        return clean
    return prefix + clean


def is_raster_image(src: str | None) -> bool:
    return bool(src and re.search(r"\.(jpe?g|png|webp)$", src, re.I))


def build_posts(data: dict) -> list[dict]:
    """Build the exact 9-post grid:
    Pinned: 1 GradRight, 2 Compost360, 3 Chess Lens
    Then:   4 CuriousPi, 5 Data Analytics, 6 MotionAI, 7 The Helping App,
            8 BamBeats, 9 Second Chance
    Awards and education do NOT appear as posts.
    """
    posts: list[dict] = []
    experience = data["experience"].get("items", [])
    projects = data["projects"].get("items", [])

    gradright = next((e for e in experience if e.get("id") == "exp-00"), None)
    if gradright:
        posts.append(
            {
                "id": "gradright",
                "kind": "role",
                "pinned": True,
                "title": "GradRight — Graddie",
                "shortTitle": gradright.get("shortTitle", "GradRight"),
                "problemShort": gradright.get("problemShort", "Students feel influenced picking a college"),
                "subtitle": f"{gradright.get('role', 'Product Intern')} · {gradright.get('startDate', '')} – {gradright.get('endDate', '')}",
                "summary": "Building Graddie, an AI decision layer that gives qualitative and factual college data and matches colleges to each student's personality.",
                "problem": gradright.get("problem", ""),
                "role": f"{gradright.get('role', 'Product Intern')} at {gradright.get('organization', 'GradRight Inc.')} ({gradright.get('location', '')}).",
                "whatIDid": [gradright["solution"]] if gradright.get("solution") else [],
                "result": [],
                "coverImage": "",
                "coverKind": "accent",
                "modalImage": "",
                "proofLinks": [{"label": "GradRight on LinkedIn", "url": gradright.get("link", "https://www.linkedin.com/company/gradright/")}],
                "href": "#post/gradright",
                "caseStudy": "",
                "conversationId": gradright.get("conversationId", "conv-exp-00"),
            }
        )

    for p in projects:
        slug = p.get("slug", "")
        case_study = f"./projects/{slug}/" if slug else ""
        cover = safe_url(p.get("coverImage")) if is_raster_image(p.get("coverImage")) else ""
        media = [m for m in p.get("media", []) if is_raster_image(m.get("src"))]
        modal_img = safe_url(media[0]["src"]) if media else cover
        posts.append(
            {
                "id": slug or p.get("id", ""),
                "kind": "project",
                "pinned": bool(p.get("pinned")),
                "title": p.get("shortTitle") or p.get("title", ""),
                "fullTitle": p.get("title", ""),
                "shortTitle": p.get("shortTitle") or p.get("title", ""),
                "problemShort": p.get("problemShort", ""),
                "subtitle": " · ".join(x for x in [p.get("category", ""), p.get("year", "")] if x),
                "summary": p.get("summary", ""),
                "problem": p.get("problem", ""),
                "role": p.get("role", ""),
                "whatIDid": p.get("whatIDid", []),
                "result": p.get("result", []),
                "planned": p.get("planned", []),
                "coverImage": cover,
                "coverKind": "photo" if cover else "solid",
                "modalImage": modal_img,
                "proofLinks": p.get("proofLinks", []),
                "href": case_study or f"#post/{slug}",
                "caseStudy": case_study,
                "conversationId": p.get("conversationId", "conv-intro"),
            }
        )

    return posts[:9]


def build_highlights(data: dict) -> list[dict]:
    """Only four highlights: About, Work, Education, Awards — all real photos."""
    return [
        {
            "id": "about",
            "label": "About",
            "cover": "./assets/images/profile-photo.jpg",
            "href": "#panel-about",
        },
        {
            "id": "work",
            "label": "Work",
            "cover": "./assets/images/projects/compost360/compost360-device.jpg",
            "href": "#panel-experience",
        },
        {
            "id": "education",
            "label": "Education",
            "cover": "./assets/images/directors-medal-2026.jpg",
            "href": "#education-section",
        },
        {
            "id": "awards",
            "label": "Awards",
            "cover": "./assets/images/anveshna-2025.jpg",
            "href": "#awards-section",
        },
    ]


def compute_stats(data: dict, posts: list[dict]) -> list[dict]:
    """Stats: posts and awards only. Volunteering is excluded from awards count."""
    academic_honors = [
        a for a in data["achievements"].get("items", [])
        if a.get("category", "").lower() != "volunteering"
    ]
    competitions = data["competitions"].get("items", [])
    return [
        {"value": len(posts), "label": "posts"},
        {"value": len(academic_honors) + len(competitions), "label": "awards"},
    ]


def person_json_ld(data: dict) -> dict:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    same_as = []
    for u in [
        profile.get("website", {}).get("url"),
        profile.get("github", {}).get("url"),
        "https://secondchancedei.wixsite.com/secondchance",
    ]:
        if u and u not in same_as:
            same_as.append(u)

    awards = []
    for a in data["achievements"].get("items", []):
        if a.get("category") == "Academic Honor":
            awards.append(f"{a['title']} — {a.get('issuer', '')}".strip(" —"))
    for c in data["competitions"].get("items", []):
        awards.append(f"{c.get('placement', '')} — {c.get('name', '')}, {c.get('organizer', '')}".strip(" —,"))

    return {
        "@type": "Person",
        "@id": site_url + "#person",
        "name": profile.get("displayName", ""),
        "alternateName": profile.get("username", ""),
        "url": site_url,
        "image": site_url + "assets/images/profile-photo.jpg",
        "jobTitle": "Product Intern",
        "description": profile.get("summary", ""),
        "email": f"mailto:{profile['email']}" if profile.get("email") else "",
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
        "alumniOf": {
            "@type": "CollegeOrUniversity",
            "name": "Dayalbagh Educational Institute (D.E.I.), Agra",
        },
        "sameAs": same_as,
        "knowsAbout": [
            "Product Management",
            "Business Analytics",
            "Python",
            "SQL",
            "Power BI",
            "Advanced Excel",
            "User Research",
            "Sustainability",
            "EdTech",
            "Artificial Intelligence",
        ],
        "award": awards,
    }


def render_tile(post: dict) -> str:
    pin_svg = ""
    if post.get("pinned"):
        pin_svg = (
            '<span class="tile-pin" aria-label="Pinned">'
            '<svg viewBox="0 0 24 24" aria-hidden="true">'
            '<path d="M16 3l5 5-4 1-4 4 1.5 4.5-1.5 1.5-4.5-4.5-5 5-1-1 5-5L3 9.5 4.5 8 9 9.5l4-4 1-4Z" fill="currentColor"/>'
            "</svg></span>"
        )
    if post["coverKind"] == "photo":
        bg_html = f'<img class="tile-photo" src="{esc(post["coverImage"])}" alt="{esc(post["shortTitle"])}">'
        cls = "post-tile is-photo"
    elif post["coverKind"] == "accent":
        bg_html = ""
        cls = "post-tile is-accent"
    else:
        bg_html = ""
        cls = "post-tile is-solid"

    return (
        f'<a class="{cls}" href="{esc(post["href"])}" data-post-id="{esc(post["id"])}" '
        f'aria-label="{esc(post["shortTitle"])}: {esc(post["problemShort"])}">'
        f"{bg_html}"
        f"{pin_svg}"
        '<span class="tile-copy">'
        f'<span class="tile-title">{esc(post["shortTitle"])}</span>'
        f'<span class="tile-problem">{esc(post["problemShort"])}</span>'
        "</span>"
        "</a>"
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
    if github:
        links.append(f'<a href="{esc(github)}" target="_blank" rel="noopener noreferrer">GitHub</a>')
    if linkedin:
        links.append(f'<a href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">LinkedIn</a>')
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
    stats = compute_stats(data, posts)

    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    handle = profile.get("username", "varundevsharma")
    display_name = profile.get("displayName", "Varun Dev Sharma")
    name_line = profile.get("nameLine", "Varun Dev Sharma | Product & Analytics")
    email = profile.get("email", "")
    linkedin = safe_url(profile.get("website", {}).get("url"))
    github = safe_url(profile.get("github", {}).get("url"))
    avatar = safe_url(profile.get("avatar")) or "./assets/images/profile-photo.jpg"
    last_updated = profile.get("lastUpdated", "2026-12-23")

    ld = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "dateModified": last_updated,
        "url": site_url,
        "mainEntity": person_json_ld(data),
    }

    stats_html = "".join(
        f'<li><strong>{esc(s["value"])}</strong> {esc(s["label"])}</li>'
        for s in stats
    )
    bio_html = "".join(f"<p>{esc(line)}</p>" for line in profile.get("bio", []))

    highlights_html = "".join(
        f'<div class="highlight-item" role="listitem">'
        f'<a class="highlight-btn" href="{esc(h["href"])}" data-deck-id="{esc(h["id"])}" aria-label="Open {esc(h["label"])} story">'
        f'<span class="highlight-ring"><span class="highlight-cover">'
        f'<img src="{esc(h["cover"])}" alt="{esc(h["label"])}">'
        f"</span></span>"
        f'<span class="highlight-label">{esc(h["label"])}</span>'
        f"</a></div>"
        for h in highlights
    )

    posts_html = "".join(render_tile(p) for p in posts)

    # Experience tab (plain structured entries, zero cartoon thumbnails or pills)
    exp_html = []
    for item in data["experience"].get("items", []):
        dates = f"{item.get('startDate', '')} – {item.get('endDate', '')}".strip(" –")
        meta_line = " · ".join(x for x in [item.get("type", ""), item.get("location", "")] if x)
        hl_html = "".join(f"<li>{esc(h)}</li>" for h in item.get("highlights", []))
        ext = safe_url(item.get("link"))
        ext_html = f'<p class="entry-link"><a href="{esc(ext)}" target="_blank" rel="noopener noreferrer">{esc(item.get("organization", ""))} on LinkedIn</a></p>' if ext else ""
        hl_block = f'<ul class="entry-list">{hl_html}</ul>' if hl_html else ""
        exp_html.append(
            '<article class="plain-entry">'
            '<div class="entry-head-row">'
            f'<div><h3 class="entry-title">{esc(item.get("role", ""))}</h3>'
            f'<p class="entry-org">{esc(item.get("organization", ""))}</p></div>'
            f'<span class="entry-date">{esc(dates)}</span>'
            "</div>"
            f'<p class="entry-meta">{esc(meta_line)}</p>'
            f'<p class="entry-body">{esc(item.get("summary", ""))}</p>'
            f"{hl_block}"
            f"{ext_html}"
            "</article>"
        )

    # About tab (Quick facts, Skills, Education, Awards & Competitions, Agent data)
    facts_html = "".join(
        f'<div class="kv-row"><span class="kv-key">{esc(f.get("label", ""))}</span>'
        f'<span class="kv-val">{esc(f.get("value", ""))}</span></div>'
        for f in profile.get("quickFacts", [])
    )

    skills_html = "".join(
        '<div class="about-sub">'
        f'<h3>{esc(cat.get("name", ""))}</h3>'
        f'<p>{esc(", ".join(it.get("name", "") for it in cat.get("items", [])))}.</p>'
        "</div>"
        for cat in data["skills"].get("categories", [])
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

    awards_html = []
    for a in data["achievements"].get("items", []):
        if a.get("category", "").lower() == "volunteering":
            continue
        awards_html.append(
            f'<li><strong>{esc(a.get("title", ""))}</strong> — {esc(a.get("issuer", ""))} ({esc(a.get("date", ""))})</li>'
        )
    for c in data["competitions"].get("items", []):
        awards_html.append(
            f'<li><strong>{esc(c.get("placement", ""))}</strong> — {esc(c.get("name", ""))}, {esc(c.get("organizer", ""))} ({esc(c.get("date", ""))})</li>'
        )

    agent_files = [
        ("projects/", "Case study pages", "./projects/"),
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
        ("data/conversations.json", "Pre-written Q&A", "./data/conversations.json"),
    ]
    agent_html = "".join(
        f'<li><a href="{esc(href)}">{esc(lbl)}</a> — {esc(desc)}</li>'
        for lbl, desc, href in agent_files
    )

    project_alt_links = "\n".join(
        f'  <link rel="alternate" type="text/html" href="./projects/{esc(p["slug"])}/" title="{esc(p["shortTitle"])} Case Study">'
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
  <meta property="og:title" content="{esc(name_line)}">
  <meta property="og:description" content="{esc(profile.get('summary', ''))}">
  <meta property="og:image" content="{esc(avatar)}">

  <link rel="canonical" href="{esc(site_url)}">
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
<body>
  <!-- Desktop Left Navigation (4 unique working destinations) -->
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

  <!-- Search Drawer -->
  <aside class="search-drawer" id="search-drawer" aria-label="Search portfolio" hidden>
    <div class="search-drawer-head">
      <h2>Search</h2>
      <button type="button" class="drawer-close-btn" id="search-drawer-close" aria-label="Close search">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
    </div>
    <div class="search-drawer-input-wrap">
      <input type="search" id="ig-search-input" placeholder="Search projects, roles, skills…" aria-label="Search projects, roles, or skills" autocomplete="off">
    </div>
    <div class="search-results" id="ig-search-results" role="listbox">
      <p class="search-hint">Try: Graddie, Compost360, Chess Lens, SQL, IIT Delhi.</p>
    </div>
  </aside>

  <!-- Mobile Top Header (minimal, zero duplicates) -->
  <header class="mobile-topbar">
    <span class="mobile-handle">{esc(handle)}</span>
  </header>

  <div class="app-stage">
    <main class="page-shell" id="main-content">
      <div class="status-banner" id="error-banner" role="alert" hidden></div>

      <!-- Profile Header -->
      <section class="profile-header" id="profile-section" aria-label="Profile header">
        <div class="avatar-col">
          <button type="button" class="avatar-ring-btn" id="avatar-story-btn" aria-label="View About story">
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

          <ul class="stats-row" id="profile-stats" aria-label="Profile statistics">{stats_html}</ul>

          <div class="bio-block">
            <h1 class="display-name" id="profile-name-line">{esc(name_line)}</h1>
            <div class="bio-lines" id="profile-bio">{bio_html}</div>
            <p class="bio-link-row">
              <a href="{esc(github)}" target="_blank" rel="noopener noreferrer">{esc(profile.get('github', {}).get('label', 'github.com/TheVee7'))}</a>
              <span> · {esc(profile.get('location', ''))}</span>
            </p>
          </div>
        </div>

        <div class="profile-actions mobile-actions">
          <a class="btn btn-primary" href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">Follow</a>
          <button type="button" class="btn btn-secondary" id="btn-open-dm-mobile">Message</button>
          <a class="btn btn-secondary" href="mailto:{esc(email)}">Email</a>
        </div>
      </section>

      <!-- Highlights (4 only, real photo covers) -->
      <section class="highlights-section" aria-label="Story highlights">
        <div class="highlights-track" id="highlights-track" role="list">{highlights_html}</div>
      </section>

      <!-- Tabs (3 only: Posts, Experience, About) -->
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
        </div>

        <div class="tab-panel" id="panel-experience" role="tabpanel" aria-labelledby="tab-experience">
          <h2 class="panel-heading">Experience</h2>
          <div class="plain-list" id="experience-list">{"".join(exp_html)}</div>
        </div>

        <div class="tab-panel" id="panel-about" role="tabpanel" aria-labelledby="tab-about">
          <h2 class="panel-heading">About</h2>
          <div class="about-layout" id="about-layout">
            <section class="about-block">
              <h2>Quick facts</h2>
              <div class="kv-list">{facts_html}</div>
            </section>
            <section class="about-block" id="skills-section">
              <h2>Skills</h2>
              {skills_html}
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
              <h2>Structured data and agent files</h2>
              <ul class="plain-bullets">{agent_html}</ul>
            </section>
          </div>
        </div>
      </section>
    </main>

    {render_footer(profile, "./")}
  </div>

  <!-- Mobile Bottom Navigation (exact same 4 unique items) -->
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

  <!-- Post View Modal (clean caption paragraphs, no boxes/pills/fake counts) -->
  <div class="modal-overlay post-modal-overlay" id="post-modal" role="dialog" aria-modal="true" aria-labelledby="post-modal-title" hidden>
    <button type="button" class="modal-nav-arrow modal-prev" id="post-prev-btn" aria-label="Previous post">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>

    <div class="post-modal-card">
      <button type="button" class="modal-close-btn" id="post-close-btn" aria-label="Close post">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>

      <div class="post-modal-media" id="post-modal-media">
        <img id="post-modal-img" src="./assets/images/profile-photo.jpg" alt="" hidden>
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

  <!-- Minimal Story Viewer (one real image + short line) -->
  <div class="story-overlay" id="story-viewer" role="dialog" aria-modal="true" aria-labelledby="story-deck-title" hidden>
    <div class="story-stage" id="story-stage">
      <div class="story-progress-bar" id="story-progress" aria-hidden="true"></div>
      <div class="story-header">
        <div class="story-deck-info">
          <img class="story-deck-avatar" id="story-deck-avatar" src="{esc(avatar)}" alt="" width="32" height="32">
          <strong id="story-deck-title"></strong>
        </div>
        <button type="button" class="story-ctrl-btn" id="story-close-btn" aria-label="Close story">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
        </button>
      </div>
      <button type="button" class="story-tap tap-prev" id="story-tap-prev" aria-label="Previous slide"></button>
      <button type="button" class="story-tap tap-next" id="story-tap-next" aria-label="Next slide"></button>
      <div class="story-media-wrap">
        <img id="story-image" src="{esc(avatar)}" alt="">
      </div>
      <p class="story-caption" id="story-caption"></p>
    </div>
  </div>

  <!-- Pre-written Q&A Direct Messages Overlay -->
  <div class="modal-overlay dm-overlay" id="dm-overlay" role="dialog" aria-modal="true" aria-labelledby="dm-thread-title" hidden>
    <div class="dm-shell view-inbox" id="dm-shell">
      <aside class="dm-inbox" aria-label="Topics">
        <div class="dm-inbox-header">
          <div>
            <h2>Messages</h2>
            <span class="dm-prewritten-note">Pre-written Q&amp;A · Not AI</span>
          </div>
          <button type="button" class="dm-close-btn" id="dm-close-inbox-btn" aria-label="Close messages">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
        </div>
        <div class="dm-thread-list" id="dm-thread-list" role="list"></div>
      </aside>
      <section class="dm-thread" aria-label="Conversation">
        <header class="dm-thread-header">
          <button type="button" class="dm-back-btn" id="dm-back-btn" aria-label="Back to topics">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </button>
          <div class="dm-thread-meta">
            <h2 id="dm-thread-title"></h2>
            <p>Pre-written answers · Choose a question below</p>
          </div>
          <button type="button" class="dm-close-btn" id="dm-close-thread-btn" aria-label="Close messages">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
        </header>
        <div class="dm-messages" id="dm-messages" role="log" aria-live="polite"></div>
        <div class="dm-prompts" id="dm-prompts" aria-label="Tappable questions"></div>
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


def generate_llms_txt(data: dict) -> str:
    profile = data["profile"]
    projects = data["projects"].get("items", [])
    display_name = profile.get("displayName", "Varun Dev Sharma")
    handle = profile.get("username", "varundevsharma")
    proj_lines = "\n".join(
        f"- [{p['title']}](projects/{p['slug']}/): {p.get('summary', '')}"
        for p in projects
    )
    return f"""# {display_name} — Portfolio

> {profile.get('nameLine', display_name)}. Built as an Instagram-inspired portfolio for humans with complete raw HTML, per-project static pages, JSON source of truth, and plain-text context for AI agents.

No JavaScript is required to read any page on this site.

## Recommended Agent Read Order

1. Read [llms-full.txt](llms-full.txt) for a complete, single-file plain-text summary.
2. Open individual static case studies under [projects/](projects/).
3. Fetch `data/*.json` for structured fields, dates, IDs, and cross-references.

## Project Case Studies (Grid Order)

1. GradRight (Graddie) — current role, summarized in [experience.json](data/experience.json).
{proj_lines}

## Structured Data (Single Source of Truth)

- [Profile](data/profile.json): Identity, bio, email (`{profile.get('email', '')}`), LinkedIn, GitHub (`{profile.get('github', {}).get('url', '')}`).
- [Experience](data/experience.json): {len(data['experience'].get('items', []))} roles — GradRight Inc. (Graddie), CuriousPi, Plantables®, Samvedna Development Society, The Helping App, Internshala, and NSS volunteering.
- [Projects](data/projects.json): {len(projects)} projects matching the 9-post grid order.
- [Education](data/education.json): MBA & B.Voc at D.E.I., Agra, plus Advance Excel Modular Course.
- [Achievements](data/achievements.json): Director's Medal, MBA Top 5 in Batch, and volunteering.
- [Competitions](data/competitions.json): IIT Delhi SimXStrat Winner, SRCC National Finalist, AWE & DEI Poster Presentation (2nd Rank), Anveshna Regional Event (3rd Prize, ₹10,000), Cause 2025, and English Debate.
- [Skills](data/skills.json): Skills across 4 categories.
- [Conversations](data/conversations.json): Pre-written Q&A threads (not AI).

## Key Visual Assets

- [Profile portrait](assets/images/profile-photo.jpg)
- [Director's Medal — 44th Convocation](assets/images/directors-medal-2026.jpg)
- [Compost360 hardware prototype](assets/images/projects/compost360/compost360-device.jpg)
- [Anveshna Regional Event award photo](assets/images/anveshna-2025.jpg)
- [Anveshna 2025 press interview](assets/images/projects/compost360/anveshna-2025-interview.jpg)
- [Chess Lens icon](assets/images/projects/chess-lens/chess-lens-icon.jpg)
- [Second Chance initiative poster](assets/images/projects/second-chance/second-chance-poster.jpg)

## Crawler Metadata

- [sitemap.xml](sitemap.xml)
- [robots.txt](robots.txt)
"""


def generate_llms_full_txt(data: dict) -> str:
    profile = data["profile"]
    lines = [
        f"# {profile.get('nameLine', profile.get('displayName', ''))}",
        "",
        "## Contact & Profile",
        "",
        f"- Name: {profile.get('displayName', '')}",
        f"- Handle: `@{profile.get('username', '')}`",
        f"- Location: {profile.get('location', '')}",
        f"- Email: {profile.get('email', '')}",
        f"- LinkedIn: {profile.get('website', {}).get('url', '')}",
        f"- GitHub: {profile.get('github', {}).get('url', '')}",
        "",
        "Bio:",
    ]
    for b in profile.get("bio", []):
        lines.append(f"- {b}")

    lines.extend(["", "## Experience", ""])
    for idx, e in enumerate(data["experience"].get("items", []), start=1):
        lines.append(
            f"{idx}. **{e.get('organization', '')} — {e.get('role', '')}** "
            f"(`{e.get('startDate', '')} – {e.get('endDate', '')}`, {e.get('location', '')} · {e.get('type', '')})"
        )
        if e.get("problem"):
            lines.append(f"   - Problem: {e['problem']}")
        if e.get("solution"):
            lines.append(f"   - Building / Solution: {e['solution']}")
        if not e.get("problem") and e.get("summary"):
            lines.append(f"   - {e['summary']}")
        for h in e.get("highlights", []):
            if e.get("problem") and h.startswith(("Problem:", "Building Graddie:")):
                continue
            lines.append(f"   - {h}")
        if e.get("link"):
            lines.append(f"   - Link: {e['link']}")

    lines.extend(["", "## Projects (Grid Order After Pinned GradRight)", ""])
    for idx, p in enumerate(data["projects"].get("items", []), start=1):
        lines.append(f"### {idx}. {p.get('title', '')} (`{p.get('year', '')}` · {p.get('status', '')})")
        lines.append(f"- Page: `projects/{p['slug']}/`")
        if p.get("summary"):
            lines.append(f"- Summary: {p['summary']}")
        if p.get("problem"):
            lines.append(f"- Problem: {p['problem']}")
        if p.get("role"):
            lines.append(f"- My role: {p['role']}")
        if p.get("whatIDid"):
            lines.append("- What I did:")
            for w in p["whatIDid"]:
                lines.append(f"  - {w}")
        if p.get("result"):
            lines.append("- Result:")
            for r in p["result"]:
                lines.append(f"  - {r}")
        if p.get("planned"):
            lines.append("- Planned (not yet built):")
            for pl in p["planned"]:
                lines.append(f"  - {pl}")
        skills = p.get("skills") or p.get("techStack") or []
        if skills:
            lines.append(f"- Skills: {', '.join(skills)}")
        for pl in p.get("proofLinks", []):
            lines.append(f"- Proof link: {pl['label']} — {pl['url']}")
        for m in p.get("media", []):
            lines.append(f"- Media ({m.get('kind', 'image')}): {m.get('description') or m.get('alt', '')}")
        lines.append("")

    lines.extend(["## Education & Certifications", ""])
    for idx, ed in enumerate(data["education"].get("items", []), start=1):
        lines.append(
            f"{idx}. **{ed.get('institution', '')}** — {ed.get('degree', '')} "
            f"(`{ed.get('startDate', '')} – {ed.get('endDate', '')}`) | {ed.get('grade', '')}"
        )

    lines.extend(["", "## Awards & Competitions", ""])
    for a in data["achievements"].get("items", []):
        if a.get("category", "").lower() == "volunteering":
            continue
        lines.append(f"- **{a.get('title', '')}** — {a.get('issuer', '')} (`{a.get('date', '')}`): {a.get('summary', '')}")
    for c in data["competitions"].get("items", []):
        lines.append(f"- **{c.get('placement', '')}** — {c.get('name', '')}, {c.get('organizer', '')} (`{c.get('date', '')}`): {c.get('summary', '')}")

    lines.extend(["", "## Skills", ""])
    for cat in data["skills"].get("categories", []):
        lines.append(f"- **{cat.get('name', '')}**: {', '.join(it.get('name', '') for it in cat.get('items', []))}")

    lines.append("")
    return "\n".join(lines)


def generate_sitemap(data: dict) -> str:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    lastmod = profile.get("lastUpdated", "2026-12-23")

    entries = [
        (site_url, "monthly", "1.0"),
        (site_url + "projects/", "monthly", "0.9"),
    ]
    for p in data["projects"].get("items", []):
        entries.append((f"{site_url}projects/{p['slug']}/", "monthly", "0.8"))
    entries.extend([
        (site_url + "llms.txt", "monthly", "0.9"),
        (site_url + "llms-full.txt", "monthly", "0.9"),
        (site_url + "data/profile.json", "monthly", "0.7"),
        (site_url + "data/experience.json", "monthly", "0.7"),
        (site_url + "data/projects.json", "monthly", "0.7"),
        (site_url + "data/education.json", "monthly", "0.6"),
        (site_url + "data/achievements.json", "monthly", "0.6"),
        (site_url + "data/competitions.json", "monthly", "0.6"),
        (site_url + "data/skills.json", "monthly", "0.6"),
        (site_url + "data/conversations.json", "monthly", "0.5"),
    ])

    body = "\n".join(
        f"""  <url>
    <loc>{xml_escape(loc)}</loc>
    <lastmod>{xml_escape(lastmod)}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>
  </url>"""
        for loc, freq, prio in entries
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{body}
</urlset>
"""


def main() -> None:
    data = {
        "profile": load_json("profile.json"),
        "experience": load_json("experience.json"),
        "projects": load_json("projects.json"),
        "education": load_json("education.json"),
        "achievements": load_json("achievements.json"),
        "competitions": load_json("competitions.json"),
        "skills": load_json("skills.json"),
        "conversations": load_json("conversations.json"),
    }

    (ROOT / "index.html").write_text(generate_index_html(data), encoding="utf-8")
    (ROOT / "llms.txt").write_text(generate_llms_txt(data), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(generate_llms_full_txt(data), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(generate_sitemap(data), encoding="utf-8")

    print("Built index.html, llms.txt, llms-full.txt, sitemap.xml.")


if __name__ == "__main__":
    main()
