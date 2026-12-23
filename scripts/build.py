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
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PROJECTS_DIR = ROOT / "projects"

ALLOWED_THEMES = {"coral", "cobalt", "mint", "tangerine", "lilac", "sunshine"}


def load_json(name: str) -> dict:
    path = DATA_DIR / name
    with path.open("r", encoding="utf-8") as fh:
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


def theme_name(value: str | None, fallback: str = "cobalt") -> str:
    return value if value in ALLOWED_THEMES else fallback


def root_rel(path: str, prefix: str) -> str:
    """Convert a ./-relative asset/page path to a path relative to prefix."""
    clean = path.strip()
    if clean.startswith("./"):
        return prefix + clean[2:]
    if clean.startswith(("https://", "http://", "mailto:", "#", "../")):
        return clean
    return prefix + clean


def build_posts(data: dict) -> list[dict]:
    """Mirror js/data.js buildPostsFeed() so raw HTML matches JS hydration."""
    posts: list[dict] = []
    projects = data["projects"].get("items", [])
    competitions = data["competitions"].get("items", [])
    experience = data["experience"].get("items", [])

    gradright = next((e for e in experience if e.get("id") == "exp-00"), None)
    if not gradright and experience:
        gradright = experience[0]
    if gradright:
        posts.append(
            {
                "id": f"post-{gradright['id']}",
                "kind": "experience",
                "badge": "Current Role",
                "title": f"{gradright.get('role', '')} @ {gradright.get('organization', '')}",
                "shortTitle": gradright.get("organization", ""),
                "year": f"{gradright.get('startDate', '')} – {gradright.get('endDate', '')}".strip(" –"),
                "status": gradright.get("location") or gradright.get("type", ""),
                "image": safe_url(gradright.get("image")) or "./assets/images/gradright-01.svg",
                "theme": theme_name(gradright.get("accentColor"), "cobalt"),
                "carousel": True,
                "caption": gradright.get("summary", ""),
                "href": "#panel-experience",
                "caseStudy": "",
                "conversationId": gradright.get("conversationId", "conv-exp-00"),
            }
        )

    for idx, p in enumerate(projects):
        slug = p.get("slug", "")
        case_study = f"./projects/{slug}/" if slug else ""
        posts.append(
            {
                "id": p.get("id", f"proj-{idx + 1}"),
                "kind": "project",
                "badge": p.get("category", "Project"),
                "title": p.get("title", "Project"),
                "shortTitle": p.get("shortTitle") or p.get("title", "Project"),
                "year": p.get("year", ""),
                "status": p.get("status", ""),
                "image": safe_url(p.get("coverImage")) or "./assets/images/project-01.svg",
                "theme": theme_name(p.get("accentTheme"), "cobalt"),
                "carousel": p.get("postType") == "carousel",
                "caption": p.get("caption") or p.get("summary", ""),
                "href": case_study or "#panel-projects",
                "caseStudy": case_study,
                "conversationId": p.get("conversationId", "conv-intro"),
            }
        )

    plantables = next((e for e in experience if e.get("id") == "exp-01"), None)
    if plantables:
        posts.append(
            {
                "id": f"post-{plantables['id']}",
                "kind": "experience",
                "badge": "R&D Intern",
                "title": f"{plantables.get('role', '')} @ {plantables.get('organization', '')}",
                "shortTitle": plantables.get("organization", ""),
                "year": f"{plantables.get('startDate', '')} – {plantables.get('endDate', '')}".strip(" –"),
                "status": plantables.get("type", ""),
                "image": safe_url(plantables.get("image")) or "./assets/images/experience-01.svg",
                "theme": theme_name(plantables.get("accentColor"), "mint"),
                "carousel": True,
                "caption": plantables.get("summary", ""),
                "href": "#panel-experience",
                "caseStudy": "",
                "conversationId": plantables.get("conversationId", "conv-exp-01"),
            }
        )

    anveshna = next((c for c in competitions if c.get("id") == "comp-04"), None)
    if anveshna:
        posts.append(
            {
                "id": f"post-{anveshna['id']}",
                "kind": "competition",
                "badge": "3rd Prize",
                "title": f"{anveshna.get('name', '')} — {anveshna.get('placement', '')}",
                "shortTitle": "Anveshna '25",
                "year": anveshna.get("date", ""),
                "status": anveshna.get("placement", ""),
                "image": safe_url(anveshna.get("image")) or "./assets/images/anveshna-2025.jpg",
                "theme": theme_name(anveshna.get("accentColor"), "tangerine"),
                "carousel": False,
                "caption": anveshna.get("summary", ""),
                "href": "#panel-info",
                "caseStudy": "",
                "conversationId": anveshna.get("conversationId", "conv-comp-01"),
            }
        )

    iitd = next((c for c in competitions if c.get("id") == "comp-01"), None)
    if iitd:
        posts.append(
            {
                "id": f"post-{iitd['id']}",
                "kind": "competition",
                "badge": "Winner",
                "title": f"{iitd.get('name', '')} — {iitd.get('organizer', '')}",
                "shortTitle": "IIT Delhi #1",
                "year": iitd.get("date", ""),
                "status": iitd.get("placement", ""),
                "image": safe_url(iitd.get("image")) or "./assets/images/competition-01.svg",
                "theme": theme_name(iitd.get("accentColor"), "cobalt"),
                "carousel": False,
                "caption": iitd.get("summary", ""),
                "href": "#panel-info",
                "caseStudy": "",
                "conversationId": iitd.get("conversationId", "conv-comp-01"),
            }
        )

    return posts


def build_highlights(data: dict) -> list[dict]:
    profile = data["profile"]
    projects = data["projects"].get("items", [])
    experience = data["experience"].get("items", [])
    education = data["education"].get("items", [])
    achievements = data["achievements"].get("items", [])
    competitions = data["competitions"].get("items", [])
    categories = data["skills"].get("categories", [])

    decks = [
        {
            "id": "about",
            "label": "About",
            "cover": safe_url(profile.get("avatar")) or "./assets/images/profile-photo.jpg",
            "theme": "coral",
            "count": max(1, len(profile.get("storySlides", []))),
            "href": "#profile-section",
        }
    ]
    if projects:
        decks.append(
            {
                "id": "projects",
                "label": "Projects",
                "cover": safe_url(projects[0].get("coverImage")) or "./assets/images/project-01.svg",
                "theme": "cobalt",
                "count": len(projects),
                "href": "#panel-projects",
            }
        )
    if experience:
        decks.append(
            {
                "id": "experience",
                "label": "Work",
                "cover": safe_url(experience[0].get("image")) or "./assets/images/experience-01.svg",
                "theme": "mint",
                "count": len(experience),
                "href": "#panel-experience",
            }
        )
    if education:
        decks.append(
            {
                "id": "education",
                "label": "Education",
                "cover": safe_url(education[0].get("image")) or "./assets/images/education-01.svg",
                "theme": "lilac",
                "count": len(education),
                "href": "#education-section",
            }
        )
    if achievements:
        decks.append(
            {
                "id": "awards",
                "label": "Awards",
                "cover": safe_url(achievements[0].get("image")) or "./assets/images/achievement-01.svg",
                "theme": "sunshine",
                "count": len(achievements),
                "href": "#achievements-section",
            }
        )
    if competitions:
        decks.append(
            {
                "id": "competitions",
                "label": "Compete",
                "cover": safe_url(competitions[0].get("image")) or "./assets/images/competition-01.svg",
                "theme": "tangerine",
                "count": len(competitions),
                "href": "#competitions-section",
            }
        )
    if categories:
        decks.append(
            {
                "id": "skills",
                "label": "Skills",
                "cover": "./assets/images/skills-01.svg",
                "theme": "coral",
                "count": len(categories),
                "href": "#panel-skills",
            }
        )
    return decks


def compute_stats(data: dict, posts: list[dict]) -> list[dict]:
    overrides = data["profile"].get("statsOverrides") or {}
    project_count = len(data["projects"].get("items", []))
    skill_count = sum(len(cat.get("items", [])) for cat in data["skills"].get("categories", []))
    award_count = len(data["achievements"].get("items", [])) + len(data["competitions"].get("items", []))
    return [
        {"value": overrides.get("posts") if overrides.get("posts") is not None else len(posts), "label": "posts"},
        {"value": overrides.get("projects") if overrides.get("projects") is not None else project_count, "label": "projects"},
        {"value": overrides.get("skills") if overrides.get("skills") is not None else skill_count, "label": "skills"},
        {"value": overrides.get("awards") if overrides.get("awards") is not None else award_count, "label": "honors"},
    ]


def person_json_ld(data: dict) -> dict:
    profile = data["profile"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    same_as = []
    if profile.get("website", {}).get("url"):
        same_as.append(profile["website"]["url"])
    if profile.get("github", {}).get("url"):
        same_as.append(profile["github"]["url"])
    for p in data["projects"].get("items", []):
        for pl in p.get("proofLinks", []):
            url = pl.get("url", "")
            if url.startswith("https://secondchancedei.wixsite.com/"):
                same_as.append(url)
    # Deduplicate preserving order
    seen: set[str] = set()
    same_as_clean = []
    for u in same_as:
        if u and u not in seen:
            seen.add(u)
            same_as_clean.append(u)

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
        "description": profile.get("summary") or profile.get("headline", ""),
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
        "sameAs": same_as_clean,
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
    carousel_svg = ""
    if post["carousel"]:
        carousel_svg = (
            '<span class="tile-carousel-icon" aria-hidden="true">'
            '<svg viewBox="0 0 24 24"><rect x="7" y="4" width="13" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="2.2"/>'
            '<path d="M4 9v9a2 2 0 0 0 2 2h9" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
            "</span>"
        )
    meta_text = post["year"] or post["status"]
    return (
        f'<a class="post-tile accent-{esc(post["theme"])}" href="{esc(post["href"])}" '
        f'data-post-id="{esc(post["id"])}" aria-label="{esc(post["title"])}">'
        f'<img src="{esc(post["image"])}" alt="{esc(post["title"])}" loading="lazy">'
        f'<span class="tile-badge-top">{esc(post["badge"])}</span>'
        f"{carousel_svg}"
        f'<span class="tile-mobile-label">{esc(post["shortTitle"])}</span>'
        f'<span class="tile-overlay">'
        f'<span class="tile-overlay-title">{esc(post["shortTitle"])}</span>'
        f'<span class="tile-overlay-meta"><span>{esc(meta_text)}</span><span>Open →</span></span>'
        f"</span>"
        f"</a>"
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
        f'<p class="footer-copy" id="footer-copy">© {esc(year)} {esc(profile.get("displayName", ""))}</p>'
        "</footer>"
    )


def render_subpage_sidebar(profile: dict, prefix: str, active: str) -> str:
    handle = profile.get("username", "varundevsharma")
    avatar = root_rel(profile.get("avatar", "./assets/images/profile-photo.jpg"), prefix)
    return f"""  <aside class="ig-sidebar" aria-label="Primary navigation">
    <a href="{prefix}index.html" class="sidebar-brand" aria-label="{esc(profile.get('displayName', ''))} home">
      <span class="sidebar-brand-icon" aria-hidden="true">
        <img src="{prefix}assets/icons/favicon.svg" alt="" width="28" height="28">
      </span>
      <span class="sidebar-brand-text">Portfolio</span>
    </a>
    <nav class="sidebar-nav">
      <a class="snav-btn{' is-active' if active == 'home' else ''}" href="{prefix}index.html" aria-label="Home">
        <span class="snav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5.5v-6.5h-5V21H4a1 1 0 0 1-1-1v-9.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg></span>
        <span class="snav-label">Home</span>
      </a>
      <a class="snav-btn{' is-active' if active == 'projects' else ''}" href="{prefix}projects/" aria-label="All projects">
        <span class="snav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><polygon points="10.2,8.4 16.5,7.5 13.8,13.8 7.5,16.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg></span>
        <span class="snav-label">Projects</span>
      </a>
      <a class="snav-btn" href="{prefix}llms-full.txt" aria-label="Plain-text context">
        <span class="snav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h9l4 4v14H6V3Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M9 12h6M9 16h6M9 8h3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></span>
        <span class="snav-label">llms-full.txt</span>
      </a>
      <a class="snav-btn" href="{prefix}data/projects.json" aria-label="Projects JSON">
        <span class="snav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5c-2 0-2.5 1.2-2.5 3v2c0 1.4-1 2-2 2 1 0 2 .6 2 2v2c0 1.8.5 3 2.5 3M16 5c2 0 2.5 1.2 2.5 3v2c0 1.4 1 2 2 2-1 0-2 .6-2 2v2c0 1.8-.5 3-2.5 3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
        <span class="snav-label">JSON Data</span>
      </a>
      <a class="snav-btn snav-profile-btn" href="{prefix}index.html" aria-label="Profile">
        <span class="snav-icon"><img src="{esc(avatar)}" alt="" width="24" height="24"></span>
        <span class="snav-label">{esc(handle)}</span>
      </a>
    </nav>
  </aside>

  <header class="mobile-topbar">
    <div class="mobile-topbar-inner">
      <a href="{prefix}index.html" class="brand-link">
        <span class="brand-handle">← {esc(handle)}</span>
      </a>
      <div class="mobile-top-actions">
        <a class="cs-top-link" href="{prefix}projects/">Projects</a>
      </div>
    </div>
  </header>"""


def generate_index_html(data: dict) -> str:
    profile = data["profile"]
    posts = build_posts(data)
    highlights = build_highlights(data)
    stats = compute_stats(data, posts)
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    handle = profile.get("username", "varundevsharma")
    display_name = profile.get("displayName", "Varun Dev Sharma")
    email = profile.get("email", "")
    linkedin = safe_url(profile.get("website", {}).get("url"))
    linkedin_label = profile.get("website", {}).get("label") or linkedin
    github = safe_url(profile.get("github", {}).get("url"))
    github_label = profile.get("github", {}).get("label") or github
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
        f'<li class="stat-pill"><strong>{esc(s["value"])}</strong><span>{esc(s["label"])}</span></li>'
        for s in stats
    )
    bio_html = "".join(f"<p>{esc(line)}</p>" for line in profile.get("bio", []))

    meta_parts = []
    if linkedin:
        meta_parts.append(
            f'<a class="meta-item" href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1.5 1.5M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.5-1.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
            f"{esc(linkedin_label)}</a>"
        )
    if github:
        meta_parts.append(
            f'<a class="meta-item" href="{esc(github)}" target="_blank" rel="noopener noreferrer">'
            f"{esc(github_label)}</a>"
        )
    if profile.get("location"):
        meta_parts.append(f'<span class="meta-item">· {esc(profile["location"])}</span>')
    meta_html = "".join(meta_parts)

    highlights_html = "".join(
        f'<div class="highlight-item" role="listitem">'
        f'<a class="highlight-btn accent-{esc(d["theme"])}" href="{esc(d["href"])}" data-deck-id="{esc(d["id"])}" '
        f'aria-label="Open {esc(d["label"])} story highlight ({esc(d["count"])} slides)">'
        f'<span class="highlight-ring"><span class="highlight-cover">'
        f'<img src="{esc(d["cover"])}" alt="{esc(d["label"])}">'
        f'</span><span class="highlight-count">{esc(d["count"])}</span></span>'
        f'<span class="highlight-label">{esc(d["label"])}</span>'
        f"</a></div>"
        for d in highlights
    )

    posts_html = "".join(render_tile(p) for p in posts)

    project_posts = [p for p in posts if p["kind"] == "project"]
    categories = ["All"] + list(dict.fromkeys(p["badge"] for p in project_posts if p["badge"]))
    filters_html = "".join(
        f'<button type="button" class="filter-pill{" is-active" if c == "All" else ""}" data-filter="{esc(c)}">{esc(c)}</button>'
        for c in categories
    )
    projects_grid_html = "".join(render_tile(p) for p in project_posts)

    # Full readable project summaries below the grid for JS-off readers & agents
    project_cards_html = []
    for p in data["projects"].get("items", []):
        slug = p.get("slug", "")
        prob_html = f'<p class="proj-brief-line"><strong>Problem:</strong> {esc(p["problem"])}</p>' if p.get("problem") else ""
        sol_html = f'<p class="proj-brief-line"><strong>Solution:</strong> {esc(p["solution"])}</p>' if p.get("solution") else ""
        planned_html = (
            f'<p class="proj-brief-line"><strong>Planned:</strong> {esc(" ".join(p["planned"]))}</p>'
            if p.get("planned")
            else ""
        )
        proof_html = "".join(
            f'<a class="post-ext-link" href="{esc(safe_url(pl["url"]))}" target="_blank" rel="noopener noreferrer">{esc(pl["label"])} ↗</a>'
            for pl in p.get("proofLinks", [])
            if safe_url(pl.get("url"))
        )
        chips = "".join(f'<span class="chip">{esc(s)}</span>' for s in (p.get("skills") or p.get("techStack") or []))
        project_cards_html.append(
            f'<article class="exp-card accent-{esc(theme_name(p.get("accentTheme"), "cobalt"))}">'
            f'<div class="exp-thumb"><img src="{esc(safe_url(p.get("coverImage")))}" alt="{esc(p.get("title", ""))}"></div>'
            f"<div>"
            f'<div class="exp-top"><div><h3 class="exp-role"><a class="cs-inline-link" href="./projects/{esc(slug)}/">{esc(p.get("title", ""))}</a></h3>'
            f'<div class="exp-org">{esc(p.get("category", ""))} · {esc(p.get("status", ""))}</div></div>'
            f'<span class="exp-date-pill">{esc(p.get("year", ""))}</span></div>'
            f'<p class="exp-summary">{esc(p.get("summary", ""))}</p>'
            f"{prob_html}{sol_html}{planned_html}"
            f'<div class="exp-bottom"><div class="chip-row">{chips}</div>'
            f'<div class="cs-card-links">{proof_html}'
            f'<a class="btn btn-sun" href="./projects/{esc(slug)}/">Full case study →</a>'
            f"</div></div></div></article>"
        )

    exp_html = []
    for item in data["experience"].get("items", []):
        hl_html = "".join(f"<li>{esc(h)}</li>" for h in item.get("highlights", []))
        chips = "".join(f'<span class="chip">{esc(s)}</span>' for s in item.get("skills", []))
        date_span = f"{item.get('startDate', '')} – {item.get('endDate', '')}".strip(" –")
        meta_line = " · ".join(x for x in [item.get("type", ""), item.get("location", "")] if x)
        ext_link = safe_url(item.get("link"))
        link_btn = (
            f'<a class="post-ext-link" href="{esc(ext_link)}" target="_blank" rel="noopener noreferrer">LinkedIn ↗</a>'
            if ext_link
            else ""
        )
        hl_block = f'<ul class="exp-highlights">{hl_html}</ul>' if hl_html else ""
        exp_html.append(
            f'<article class="exp-card accent-{esc(theme_name(item.get("accentColor"), "cobalt"))}">'
            f'<div class="exp-thumb"><img src="{esc(safe_url(item.get("image")))}" alt=""></div>'
            f"<div>"
            f'<div class="exp-top"><div><h3 class="exp-role">{esc(item.get("role", ""))}</h3>'
            f'<div class="exp-org">{esc(item.get("organization", ""))}</div></div>'
            f'<span class="exp-date-pill">{esc(date_span)}</span></div>'
            f'<div class="exp-meta-line">{esc(meta_line)}</div>'
            f'<p class="exp-summary">{esc(item.get("summary", ""))}</p>'
            f"{hl_block}"
            f'<div class="exp-bottom"><div class="chip-row">{chips}</div>'
            f'<div class="cs-card-links">{link_btn}'
            f'<button type="button" class="btn btn-sun dm-jump-btn" data-conv="{esc(item.get("conversationId", "conv-exp-01"))}">More details</button>'
            f"</div></div></div></article>"
        )

    skills_cats_html = []
    for cat in data["skills"].get("categories", []):
        rows = "".join(
            f'<div class="skill-row"><span class="skill-name">{esc(it.get("name", ""))}</span>'
            f'<span class="skill-level">{esc(it.get("level") or it.get("focus") or "Skill")}</span></div>'
            for it in cat.get("items", [])
        )
        skills_cats_html.append(
            f'<article class="skill-card accent-{esc(theme_name(cat.get("accentColor"), "cobalt"))}">'
            f'<div class="skill-card-head">{esc(cat.get("name", ""))}</div>'
            f'<div class="skill-items">{rows}</div></article>'
        )
    tools = data["skills"].get("tools", [])
    tools_html = (
        '<div class="skills-extras"><div class="mini-bento-card"><h3>Tools &amp; Platforms</h3><div class="chip-row">'
        + "".join(f'<span class="chip">{esc(t)}</span>' for t in tools)
        + "</div></div></div>"
        if tools
        else ""
    )

    quick_facts_html = "".join(
        f'<div class="skill-row"><span class="skill-name">{esc(f.get("label", ""))}</span>'
        f'<span class="skill-level">{esc(f.get("value", ""))}</span></div>'
        for f in profile.get("quickFacts", [])
    )

    edu_parts = []
    for ed in data["education"].get("items", []):
        ed_dates = f"{ed.get('startDate', '')} – {ed.get('endDate', '')}".strip(" –")
        ed_meta = " · ".join(x for x in [ed.get("field", ""), ed.get("location", ""), ed_dates] if x)
        ed_chips = "".join(f'<span class="chip">{esc(c)}</span>' for c in ed.get("coursework", []))
        edu_parts.append(
            f'<article class="info-item-card accent-{esc(theme_name(ed.get("accentColor"), "lilac"))}">'
            f'<h3>{esc(ed.get("degree", ""))}</h3>'
            f'<div class="info-item-sub">{esc(ed.get("institution", ""))}</div>'
            f"<p>{esc(ed_meta)}</p>"
            f'<div class="chip-row">{ed_chips}</div>'
            f'<div class="info-item-footer"><span class="chip">{esc(ed.get("grade") or "Completed")}</span></div>'
            f"</article>"
        )
    edu_html = "".join(edu_parts)

    ach_parts = []
    for a in data["achievements"].get("items", []):
        img_url = safe_url(a.get("image"))
        is_photo = bool(img_url and re.search(r"\.(jpe?g|png|webp)$", img_url, re.I))
        photo_html = (
            f'<div class="info-item-photo is-contain"><img src="{esc(img_url)}" alt="{esc(a.get("title", ""))}" loading="lazy"></div>'
            if is_photo
            else ""
        )
        ach_parts.append(
            f'<article class="info-item-card accent-{esc(theme_name(a.get("accentColor"), "sunshine"))}">'
            f"{photo_html}"
            f'<h3>{esc(a.get("title", ""))}</h3>'
            f'<div class="info-item-sub">{esc(" · ".join(x for x in [a.get("issuer", ""), a.get("date", "")] if x))}</div>'
            f'<p>{esc(a.get("summary", ""))}</p>'
            f'<div class="info-item-footer"><span class="chip">{esc(a.get("metric") or a.get("category") or "Award")}</span>'
            f'<button type="button" class="filter-pill dm-info-btn" data-conv="{esc(a.get("conversationId", "conv-ach-01"))}">More details</button></div>'
            f"</article>"
        )
    ach_html = "".join(ach_parts)

    comp_parts = []
    for c in data["competitions"].get("items", []):
        img_url = safe_url(c.get("image"))
        is_photo = bool(img_url and re.search(r"\.(jpe?g|png|webp)$", img_url, re.I))
        photo_html = (
            f'<div class="info-item-photo"><img src="{esc(img_url)}" alt="{esc(c.get("name", ""))}" loading="lazy"></div>'
            if is_photo
            else ""
        )
        deliv_chips = "".join(f'<span class="chip">{esc(d)}</span>' for d in c.get("deliverables", []))
        comp_parts.append(
            f'<article class="info-item-card accent-{esc(theme_name(c.get("accentColor"), "coral"))}">'
            f"{photo_html}"
            f'<h3>{esc(c.get("name", ""))}</h3>'
            f'<div class="info-item-sub">{esc(" · ".join(x for x in [c.get("organizer", ""), c.get("date", "")] if x))}</div>'
            f'<p>{esc(c.get("summary", ""))}</p>'
            f'<div class="chip-row">{deliv_chips}</div>'
            f'<div class="info-item-footer"><span class="chip">{esc(c.get("placement") or c.get("category") or "Entry")}</span>'
            f'<button type="button" class="filter-pill dm-info-btn" data-conv="{esc(c.get("conversationId", "conv-comp-01"))}">More details</button></div>'
            f"</article>"
        )
    comp_html = "".join(comp_parts)

    agent_files = [
        ("projects/", "Dedicated case-study pages", "./projects/"),
        ("llms.txt", "Concise AI overview", "./llms.txt"),
        ("llms-full.txt", "Full plain-text context", "./llms-full.txt"),
        ("robots.txt", "Crawler directives", "./robots.txt"),
        ("sitemap.xml", "Static XML sitemap", "./sitemap.xml"),
        ("data/profile.json", "Identity & bio", "./data/profile.json"),
        ("data/projects.json", "Project case studies", "./data/projects.json"),
        ("data/experience.json", "Roles & highlights", "./data/experience.json"),
        ("data/education.json", "Degrees & courses", "./data/education.json"),
        ("data/achievements.json", "Awards & volunteering", "./data/achievements.json"),
        ("data/competitions.json", "Competitions & honors", "./data/competitions.json"),
        ("data/skills.json", "Capabilities & tools", "./data/skills.json"),
        ("data/conversations.json", "DM thread scripts", "./data/conversations.json"),
    ]
    data_links_html = "".join(
        f'<a class="data-link-card" href="{esc(href)}"><strong>{esc(label)}</strong><span>{esc(desc)}</span></a>'
        for label, desc, href in agent_files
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
  <title>{esc(display_name)} (@{esc(handle)}) • Portfolio</title>
  <meta name="description" content="{esc(profile.get('summary') or profile.get('headline', ''))}">
  <meta name="author" content="{esc(display_name)}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#FFFFFF">

  <script>document.documentElement.classList.add("js");</script>

  <!-- Open Graph / Social Sharing -->
  <meta property="og:type" content="profile">
  <meta property="og:title" content="{esc(display_name)} (@{esc(handle)}) • Portfolio">
  <meta property="og:description" content="{esc(profile.get('headline', ''))}">
  <meta property="og:image" content="{esc(avatar)}">
  <meta property="profile:username" content="{esc(handle)}">

  <!-- Twitter / X Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(display_name)} (@{esc(handle)}) • Portfolio">
  <meta name="twitter:description" content="{esc(profile.get('headline', ''))}">
  <meta name="twitter:image" content="{esc(avatar)}">

  <!-- AI Agent & Machine-Readable Discovery Links -->
  <link rel="canonical" href="{esc(site_url)}">
  <link rel="icon" type="image/svg+xml" href="./assets/icons/favicon.svg">
  <link rel="alternate" type="text/plain" href="./llms.txt" title="LLM Discovery Guide">
  <link rel="alternate" type="text/plain" href="./llms-full.txt" title="Full Portfolio Context (Plain Text)">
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

  <!-- Structured Data (Schema.org JSON-LD) -->
  <script type="application/ld+json">
  {json.dumps(ld, indent=2, ensure_ascii=False)}
  </script>

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Inter:wght@400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">

  <link rel="stylesheet" href="./css/style.css">
</head>
<body>
  <!-- Modern Instagram Desktop Left Navigation Sidebar -->
  <aside class="ig-sidebar" id="ig-sidebar" aria-label="Primary navigation">
    <a href="#tab/posts" class="sidebar-brand" id="brand-link" aria-label="{esc(display_name)} home">
      <span class="sidebar-brand-icon" aria-hidden="true">
        <img src="./assets/icons/favicon.svg" alt="" width="28" height="28">
      </span>
      <span class="sidebar-brand-text" id="sidebar-brand-text">Portfolio</span>
    </a>

    <nav class="sidebar-nav">
      <button type="button" class="snav-btn is-active" data-nav="profile" aria-label="Home">
        <span class="snav-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5.5v-6.5h-5V21H4a1 1 0 0 1-1-1v-9.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
        </span>
        <span class="snav-label">Home</span>
      </button>

      <button type="button" class="snav-btn" id="sidebar-search-btn" data-nav="search" aria-expanded="false" aria-controls="search-drawer" aria-label="Search">
        <span class="snav-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-3.5-3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
        </span>
        <span class="snav-label">Search</span>
      </button>

      <button type="button" class="snav-btn" data-nav="projects" aria-label="Projects">
        <span class="snav-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><polygon points="10.2,8.4 16.5,7.5 13.8,13.8 7.5,16.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>
        </span>
        <span class="snav-label">Explore</span>
      </button>

      <button type="button" class="snav-btn" data-nav="stories" aria-label="Stories">
        <span class="snav-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 8.5h18M9 3l2.2 5.5M14.5 3l2.2 5.5" fill="none" stroke="currentColor" stroke-width="1.7"/><polygon points="10.2,11.6 15.8,14.8 10.2,18" fill="currentColor"/></svg>
        </span>
        <span class="snav-label">Stories</span>
      </button>

      <button type="button" class="snav-btn" data-nav="messages" aria-label="Messages">
        <span class="snav-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.5 3.5L2.5 10.8l7.2 3 3 7.2L21.5 3.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M9.7 13.8l11.8-10.3" fill="none" stroke="currentColor" stroke-width="2"/></svg>
          <span class="unread-badge" id="nav-unread-badge" hidden>0</span>
        </span>
        <span class="snav-label">Messages</span>
      </button>

      <button type="button" class="snav-btn" data-nav="info" aria-label="About and Data">
        <span class="snav-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4.5L5 21V4a1 1 0 0 1 1-1Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
        </span>
        <span class="snav-label">About</span>
      </button>

      <button type="button" class="snav-btn snav-profile-btn" data-nav="profile" aria-label="Profile">
        <span class="snav-icon">
          <img id="nav-mini-avatar" src="{esc(avatar)}" alt="" width="24" height="24">
        </span>
        <span class="snav-label">Profile</span>
      </button>
    </nav>

    <div class="sidebar-footer">
      <button type="button" class="snav-btn" id="sidebar-more-btn" aria-label="More options">
        <span class="snav-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
        </span>
        <span class="snav-label">More</span>
      </button>
    </div>
  </aside>

  <!-- Slide-out Instagram Search Drawer -->
  <aside class="search-drawer" id="search-drawer" aria-label="Search portfolio" hidden>
    <div class="search-drawer-head">
      <h2>Search</h2>
      <button type="button" class="drawer-close-btn" id="search-drawer-close" aria-label="Close search">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
      </button>
    </div>
    <div class="search-drawer-input-wrap" id="search-wrap">
      <svg class="search-icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-3.5-3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      <input type="search" id="ig-search-input" placeholder="Search projects, skills, awards…" aria-label="Search projects, skills, roles, or honors" autocomplete="off">
    </div>
    <div class="search-results" id="ig-search-results" role="listbox">
      <div class="search-quick-hint">Try searching: <strong>Graddie</strong>, <strong>CuriousPi</strong>, <strong>Compost360</strong>, <strong>Chess</strong>, or <strong>IIT Delhi</strong>.</div>
    </div>
  </aside>

  <!-- Mobile Top Header -->
  <header class="mobile-topbar" id="topbar">
    <div class="mobile-topbar-inner">
      <a href="#tab/posts" class="brand-link" id="mobile-brand-link" aria-label="Go to profile home">
        <span class="brand-handle" id="topbar-handle">{esc(handle)}</span>
        <span class="brand-verified" aria-hidden="true">
          <svg viewBox="0 0 24 24"><path d="M12 2l2.6 2.8 3.8-.5.8 3.7L22 10.7 19.7 14l.6 3.8-3.7.8L14 22l-3.3-2.3-3.8.6-.8-3.7L2 13.3 4.3 10l-.6-3.8 3.7-.8L10 2l2 2Z" fill="#0095F6"/><path d="M8.5 12.2l2.4 2.4 4.8-5" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </span>
        <svg class="brand-chevron" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
      </a>

      <div class="mobile-top-actions">
        <button type="button" class="mtop-btn" data-nav="messages" aria-label="Messages">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.5 3.5L2.5 10.8l7.2 3 3 7.2L21.5 3.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
          <span class="unread-badge" id="mtop-unread-badge" hidden>0</span>
        </button>
        <button type="button" class="mtop-btn" id="mobile-menu-btn" aria-label="Options menu">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"/></svg>
        </button>
      </div>
    </div>
  </header>

  <!-- Main Content Stage -->
  <div class="app-stage">
    <main class="page-shell" id="main-content">
      <div class="status-banner" id="error-banner" role="alert" hidden></div>

      <!-- Instagram Profile Header -->
      <section class="profile-card" aria-label="Profile header" id="profile-section">
        <div class="profile-layout">
          <div class="avatar-column">
            <button type="button" class="ig-note-bubble" id="profile-note-btn" aria-label="Open intro note">
              <span class="ig-note-text" id="profile-status">{esc(profile.get('availabilityStatus', ''))}</span>
            </button>
            <button type="button" class="avatar-ring-btn" id="avatar-story-btn" aria-label="View intro story">
              <span class="avatar-ring">
                <span class="avatar-inner">
                  <img id="profile-avatar" src="{esc(avatar)}" alt="{esc(display_name)}" width="150" height="150">
                </span>
              </span>
            </button>
          </div>

          <div class="profile-top-row">
            <div class="handle-wrap">
              <span class="profile-handle" id="profile-username">{esc(handle)}</span>
              <span class="verified-badge" title="Verified" aria-label="Verified badge">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.6 2.8 3.8-.5.8 3.7L22 10.7 19.7 14l.6 3.8-3.7.8L14 22l-3.3-2.3-3.8.6-.8-3.7L2 13.3 4.3 10l-.6-3.8 3.7-.8L10 2l2 2Z" fill="#0095F6"/><path d="M8.5 12.2l2.4 2.4 4.8-5" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
              </span>
            </div>
            <div class="profile-actions desktop-actions">
              <button type="button" class="btn btn-ig-follow" id="btn-follow" aria-pressed="false">
                <span id="btn-follow-label">Follow</span>
              </button>
              <button type="button" class="btn btn-ig-secondary" id="btn-open-dm">Message</button>
              <a class="btn btn-ig-secondary" id="btn-email-direct" href="mailto:{esc(email)}">Email</a>
              <button type="button" class="btn btn-ig-icon" id="btn-open-options" aria-label="More options" title="More options">
                <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="1.8" fill="currentColor"/><circle cx="12" cy="12" r="1.8" fill="currentColor"/><circle cx="19" cy="12" r="1.8" fill="currentColor"/></svg>
              </button>
            </div>
          </div>

          <ul class="stats-row" id="profile-stats" aria-label="Profile statistics">{stats_html}</ul>

          <div class="bio-block">
            <div class="name-line">
              <h1 class="display-name" id="profile-display-name">{esc(display_name)}</h1>
              <span class="pronouns-tag" id="profile-pronouns" hidden></span>
            </div>
            <p class="headline-pill" id="profile-headline">{esc(profile.get('headline', ''))}</p>
            <div class="bio-lines" id="profile-bio">{bio_html}</div>
            <div class="meta-links" id="profile-meta">{meta_html}</div>
          </div>

          <div class="mobile-actions-row">
            <button type="button" class="btn btn-ig-follow" id="btn-follow-mobile" aria-pressed="false">Follow</button>
            <button type="button" class="btn btn-ig-secondary" id="btn-open-dm-mobile">Message</button>
            <a class="btn btn-ig-secondary" id="btn-email-mobile" href="mailto:{esc(email)}">Email</a>
            <button type="button" class="btn btn-ig-secondary btn-ig-compact" id="btn-play-intro" aria-label="Play stories" title="Play stories">
              <svg viewBox="0 0 24 24" aria-hidden="true"><polygon points="8,5 19,12 8,19" fill="currentColor"/></svg>
            </button>
          </div>
          <div class="social-row" id="social-links" aria-label="Social links" hidden></div>
        </div>
      </section>

      <!-- Story Highlights Row -->
      <section class="highlights-section" aria-label="Story highlights" id="highlights-section">
        <button type="button" class="circle-arrow-btn hl-arrow hl-arrow-prev" id="highlights-prev" aria-label="Scroll highlights left">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </button>
        <div class="highlights-track" id="highlights-track" role="list">{highlights_html}</div>
        <button type="button" class="circle-arrow-btn hl-arrow hl-arrow-next" id="highlights-next" aria-label="Scroll highlights right">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </button>
      </section>

      <!-- Profile Tabs (all panels visible without JS; JS activates tab switching) -->
      <section class="tabs-section" aria-label="Portfolio sections">
        <div class="tabs-bar" role="tablist" aria-label="Profile tabs">
          <button type="button" class="tab-btn is-active" role="tab" aria-selected="true" aria-controls="panel-posts" id="tab-posts" data-tab="posts">
            <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M9 3v18M15 3v18M3 9h18M3 15h18" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>
            <span>Posts</span>
          </button>
          <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="panel-projects" id="tab-projects" data-tab="projects">
            <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4" fill="none" stroke="currentColor" stroke-width="1.8"/><polygon points="10,8.5 16,12 10,15.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>
            <span>Projects</span>
          </button>
          <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="panel-experience" id="tab-experience" data-tab="experience">
            <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>
            <span>Work</span>
          </button>
          <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="panel-skills" id="tab-skills" data-tab="skills">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.6 6.2L21 11l-6.4 2.8L12 20l-2.6-6.2L3 11l6.4-2.8L12 2Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>
            <span>Skills</span>
          </button>
          <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="panel-info" id="tab-info" data-tab="info">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4.5L5 21V4a1 1 0 0 1 1-1Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>
            <span>About</span>
          </button>
        </div>

        <div class="tab-panel is-active" id="panel-posts" role="tabpanel" aria-labelledby="tab-posts">
          <h2 class="panel-heading">Posts</h2>
          <div class="posts-grid" id="posts-grid" aria-live="polite">{posts_html}</div>
        </div>

        <div class="tab-panel" id="panel-projects" role="tabpanel" aria-labelledby="tab-projects">
          <h2 class="panel-heading">Projects — Case Studies</h2>
          <div class="filter-bar" id="project-filters" role="group" aria-label="Filter projects by category">{filters_html}</div>
          <div class="posts-grid projects-grid" id="projects-grid">{projects_grid_html}</div>
          <div class="timeline-list projects-static-list" id="projects-static-list">{"".join(project_cards_html)}</div>
        </div>

        <div class="tab-panel" id="panel-experience" role="tabpanel" aria-labelledby="tab-experience">
          <h2 class="panel-heading">Experience</h2>
          <div class="timeline-list" id="experience-list">{"".join(exp_html)}</div>
        </div>

        <div class="tab-panel" id="panel-skills" role="tabpanel" aria-labelledby="tab-skills">
          <h2 class="panel-heading">Skills &amp; Tools</h2>
          <div class="skills-layout" id="skills-layout">
            <div class="skills-grid">{"".join(skills_cats_html)}</div>
            {tools_html}
          </div>
        </div>

        <div class="tab-panel" id="panel-info" role="tabpanel" aria-labelledby="tab-info">
          <h2 class="panel-heading">About, Education &amp; Honors</h2>
          <div class="info-layout" id="info-layout">
            <section class="info-section-card">
              <div class="info-section-head"><h2><span class="head-swatch accent-mint"></span>Quick Facts</h2></div>
              <div class="skills-grid">{quick_facts_html}</div>
            </section>
            <section class="info-section-card" id="education-section">
              <div class="info-section-head"><h2><span class="head-swatch accent-lilac"></span>Education</h2></div>
              <div class="info-cards-grid">{edu_html}</div>
            </section>
            <section class="info-section-card" id="achievements-section">
              <div class="info-section-head"><h2><span class="head-swatch accent-sunshine"></span>Achievements</h2></div>
              <div class="info-cards-grid">{ach_html}</div>
            </section>
            <section class="info-section-card" id="competitions-section">
              <div class="info-section-head"><h2><span class="head-swatch accent-coral"></span>Competitions</h2></div>
              <div class="info-cards-grid">{comp_html}</div>
            </section>
            <section class="info-section-card" id="agent-data-section">
              <div class="info-section-head"><h2><span class="head-swatch accent-cobalt"></span>Agent-Friendly Data</h2></div>
              <p style="margin:0 0 14px;color:var(--ink-secondary);font-size:0.9rem;">Structured JSON, static project pages, and discovery files generated from one source of truth.</p>
              <div class="data-links-grid">{data_links_html}</div>
            </section>
          </div>
        </div>
      </section>
    </main>

    {render_footer(profile, "./")}
  </div>

  <!-- Mobile Bottom Navigation Bar -->
  <nav class="mobile-bottom-nav" aria-label="Mobile navigation">
    <button type="button" class="mnav-btn is-active" data-nav="profile" aria-label="Home">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5.5v-6.5h-5V21H4a1 1 0 0 1-1-1v-9.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
    </button>
    <button type="button" class="mnav-btn" id="mobile-search-btn" data-nav="search" aria-label="Search">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-3.5-3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    </button>
    <button type="button" class="mnav-btn" data-nav="stories" aria-label="Stories">
      <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><polygon points="10,8.5 16,12 10,15.5" fill="currentColor"/></svg>
    </button>
    <button type="button" class="mnav-btn" data-nav="messages" aria-label="Direct messages">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.5 3.5L2.5 10.8l7.2 3 3 7.2L21.5 3.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
      <span class="unread-badge" id="mobile-unread-badge" hidden>0</span>
    </button>
    <button type="button" class="mnav-btn mnav-avatar-btn" data-nav="info" aria-label="About and data">
      <img id="mobile-nav-avatar" src="{esc(avatar)}" alt="" width="24" height="24">
    </button>
  </nav>

  <!-- Options Menu Sheet (••• / More) -->
  <div class="modal-overlay options-overlay" id="options-modal" role="dialog" aria-modal="true" aria-label="Profile options" hidden>
    <div class="ig-options-sheet">
      <a class="ig-option-row" id="opt-linkedin" href="{esc(linkedin)}" target="_blank" rel="noopener noreferrer">LinkedIn profile</a>
      <a class="ig-option-row" id="opt-github" href="{esc(github)}" target="_blank" rel="noopener noreferrer">GitHub profile</a>
      <a class="ig-option-row" id="opt-email" href="mailto:{esc(email)}">Email Varun</a>
      <a class="ig-option-row" href="./projects/">All project case studies</a>
      <button type="button" class="ig-option-row" id="opt-stories">Play story highlights</button>
      <button type="button" class="ig-option-row" id="opt-copy-link">Copy profile link</button>
      <button type="button" class="ig-option-row" id="opt-json">View JSON data &amp; llms.txt</button>
      <button type="button" class="ig-option-row ig-option-cancel" id="opt-cancel">Cancel</button>
    </div>
  </div>

  <!-- Post Detail Modal (hydrated dynamically on click) -->
  <div class="modal-overlay post-modal-overlay" id="post-modal" role="dialog" aria-modal="true" aria-labelledby="post-modal-title" hidden>
    <button type="button" class="modal-nav-arrow modal-prev" id="post-prev-btn" aria-label="Previous post">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>

    <div class="post-modal-card">
      <button type="button" class="modal-close-btn" id="post-close-btn" aria-label="Close post">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
      </button>

      <div class="post-modal-media" id="post-modal-media" title="Double-click to like">
        <span class="media-badge" id="post-modal-badge" hidden></span>
        <img id="post-modal-img" src="./assets/images/profile-photo.jpg" alt="">
        <span class="media-heart-burst" id="media-heart-burst" aria-hidden="true">
          <svg viewBox="0 0 24 24"><path d="M12 20.4l-1.3-1.2C5.2 14.3 2 11.4 2 7.8 2 4.9 4.2 2.8 7 2.8c1.6 0 3.2.8 4.1 2l.9 1.2.9-1.2c.9-1.2 2.5-2 4.1-2 2.8 0 5 2.1 5 5 0 3.6-3.2 6.5-8.7 11.4L12 20.4Z" fill="#FFFFFF"/></svg>
        </span>
      </div>

      <div class="post-modal-side">
        <div class="post-modal-header">
          <img class="mini-avatar" id="post-modal-avatar" src="{esc(avatar)}" alt="" width="34" height="34">
          <div class="post-modal-author">
            <strong id="post-modal-handle">{esc(handle)}</strong>
            <span id="post-modal-subtitle"></span>
          </div>
        </div>

        <div class="post-modal-body" id="post-modal-body">
          <h2 id="post-modal-title"></h2>
          <p class="post-caption" id="post-modal-caption"></p>
          <div id="post-modal-details"></div>
        </div>

        <div class="post-modal-footer">
          <div class="post-action-icons">
            <button type="button" class="icon-action-btn" id="post-like-btn" aria-label="Like post" aria-pressed="false">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.4l-1.3-1.2C5.2 14.3 2 11.4 2 7.8 2 4.9 4.2 2.8 7 2.8c1.6 0 3.2.8 4.1 2l.9 1.2.9-1.2c.9-1.2 2.5-2 4.1-2 2.8 0 5 2.1 5 5 0 3.6-3.2 6.5-8.7 11.4L12 20.4Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
            </button>
            <button type="button" class="icon-action-btn" id="post-comment-dm-btn" aria-label="Open details in DM">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-12.5 7.5L3 20.5l1.6-5.2A8.5 8.5 0 1 1 21 11.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
            </button>
            <button type="button" class="icon-action-btn" id="post-share-btn" aria-label="Copy link to post">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.5 3.5L2.5 10.8l7.2 3 3 7.2L21.5 3.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
            </button>
            <button type="button" class="icon-action-btn save-right" id="post-save-btn" aria-label="Save post" aria-pressed="false">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4.5L5 21V4a1 1 0 0 1 1-1Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
            </button>
          </div>
          <div class="post-meta-foot">
            <span class="post-counter" id="post-modal-counter"></span>
            <div class="post-foot-actions">
              <a class="post-case-study-link" id="post-case-study-link" href="./projects/" hidden>Full case study →</a>
              <button type="button" class="post-dm-link-btn" id="post-more-details-btn">More details in DM →</button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <button type="button" class="modal-nav-arrow modal-next" id="post-next-btn" aria-label="Next post">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>
  </div>

  <!-- Story Viewer (hydrated dynamically) -->
  <div class="story-overlay" id="story-viewer" role="dialog" aria-modal="true" aria-labelledby="story-deck-title" hidden>
    <div class="story-desktop-top">
      <span class="story-top-wordmark">{esc(handle)}</span>
      <button type="button" class="story-top-close" id="story-outer-close-btn" aria-label="Close stories">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
      </button>
    </div>

    <div class="story-carousel-row">
      <button type="button" class="story-peek story-peek-prev" id="story-peek-prev" aria-label="Previous highlight deck" hidden>
        <img class="peek-bg" id="peek-prev-bg" alt="">
        <span class="peek-center">
          <span class="peek-ring"><img id="peek-prev-avatar" alt=""></span>
          <strong id="peek-prev-label"></strong>
        </span>
      </button>

      <button type="button" class="story-arrow story-arrow-prev" id="story-prev-btn" aria-label="Previous story slide">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
      </button>

      <div class="story-cube-viewport" id="story-cube-viewport">
        <div class="story-cube-track" id="story-cube-track">
          <div class="story-stage theme-coral" id="story-stage">
            <div class="story-bg-pattern" aria-hidden="true"></div>
            <div class="story-deco-circle" aria-hidden="true"></div>
            <div class="story-deco-arc" aria-hidden="true"></div>
            <svg class="story-deco-squiggle" viewBox="0 0 120 40" fill="none" aria-hidden="true">
              <path d="M6 26 Q22 4 38 26 T70 26 T102 26" stroke="currentColor" stroke-width="8" stroke-linecap="round"/>
            </svg>

            <div class="story-chrome-top">
              <div class="story-progress-bar" id="story-progress" aria-hidden="true"></div>
              <div class="story-header">
                <div class="story-deck-info">
                  <img class="story-deck-avatar" id="story-deck-avatar" src="{esc(avatar)}" alt="" width="32" height="32">
                  <div class="story-deck-text">
                    <strong id="story-deck-title"></strong>
                    <span id="story-slide-meta"></span>
                  </div>
                </div>
                <div class="story-header-controls">
                  <button type="button" class="story-ctrl-btn" id="story-pause-btn" aria-label="Pause story" aria-pressed="false">
                    <svg class="icon-pause" viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1" fill="currentColor"/><rect x="14" y="5" width="4" height="14" rx="1" fill="currentColor"/></svg>
                    <svg class="icon-play" viewBox="0 0 24 24" aria-hidden="true" hidden><polygon points="7,5 19,12 7,19" fill="currentColor"/></svg>
                  </button>
                  <button type="button" class="story-ctrl-btn" id="story-close-btn" aria-label="Close story viewer">
                    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>
                  </button>
                </div>
              </div>
            </div>

            <button type="button" class="story-tap-zone tap-prev" id="story-tap-prev" aria-label="Previous slide"></button>
            <button type="button" class="story-tap-zone tap-next" id="story-tap-next" aria-label="Next slide"></button>

            <div class="story-content" id="story-content">
              <div class="story-top-meta">
                <span class="story-eyebrow" id="story-eyebrow"></span>
                <span class="story-date-pill" id="story-date"></span>
              </div>

              <div class="story-media-frame" id="story-media-frame">
                <img id="story-image" src="{esc(avatar)}" alt="">
                <span class="story-media-badge" id="story-badge"></span>
              </div>

              <div class="story-copy-card">
                <h2 class="story-title" id="story-title"></h2>
                <p class="story-body" id="story-body"></p>
                <div class="story-tags" id="story-tags"></div>
              </div>
            </div>

            <div class="story-heart-burst" id="story-heart-burst" aria-hidden="true"></div>

            <div class="story-footer">
              <button type="button" class="story-cta-btn" id="story-more-btn">
                <span>More details in DM…</span>
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.5 3.5L2.5 10.8l7.2 3 3 7.2L21.5 3.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
              </button>
              <button type="button" class="story-heart-btn" id="story-heart-btn" aria-label="Like story" aria-pressed="false">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.4l-1.3-1.2C5.2 14.3 2 11.4 2 7.8 2 4.9 4.2 2.8 7 2.8c1.6 0 3.2.8 4.1 2l.9 1.2.9-1.2c.9-1.2 2.5-2 4.1-2 2.8 0 5 2.1 5 5 0 3.6-3.2 6.5-8.7 11.4L12 20.4Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
              </button>
            </div>
          </div>
        </div>
      </div>

      <button type="button" class="story-arrow story-arrow-next" id="story-next-btn" aria-label="Next story slide">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
      </button>

      <button type="button" class="story-peek story-peek-next" id="story-peek-next" aria-label="Next highlight deck" hidden>
        <img class="peek-bg" id="peek-next-bg" alt="">
        <span class="peek-center">
          <span class="peek-ring"><img id="peek-next-avatar" alt=""></span>
          <strong id="peek-next-label"></strong>
        </span>
      </button>
    </div>
  </div>

  <!-- Direct Messages Interface (hydrated dynamically) -->
  <div class="modal-overlay dm-overlay" id="dm-overlay" role="dialog" aria-modal="true" aria-labelledby="dm-thread-title" hidden>
    <div class="dm-shell view-inbox" id="dm-shell">
      <aside class="dm-inbox" aria-label="Conversations list">
        <div class="dm-inbox-header">
          <div>
            <span class="dm-inbox-handle" id="dm-inbox-handle">{esc(handle)}</span>
            <h2 class="dm-inbox-title">Messages</h2>
          </div>
          <button type="button" class="story-ctrl-btn dm-close-btn" id="dm-close-inbox-btn" aria-label="Close messages">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
          </button>
        </div>
        <div class="dm-inbox-note">
          <span class="dm-tab-label">Primary</span>
          <span class="dm-note-sub">Guided · Not AI</span>
        </div>
        <div class="dm-thread-list" id="dm-thread-list" role="list"></div>
      </aside>

      <section class="dm-thread" aria-label="Active conversation">
        <header class="dm-thread-header">
          <button type="button" class="dm-back-btn" id="dm-back-btn" aria-label="Back to conversations">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
            <span class="dm-back-label" id="dm-back-label">Back</span>
          </button>

          <img class="dm-thread-avatar" id="dm-thread-avatar" src="{esc(avatar)}" alt="" width="40" height="40">
          <div class="dm-thread-meta">
            <h2 id="dm-thread-title"></h2>
            <p id="dm-thread-subtitle"></p>
          </div>

          <div class="dm-header-actions">
            <button type="button" class="dm-mini-btn" id="dm-skip-btn" title="Show all messages immediately">Skip</button>
            <button type="button" class="story-ctrl-btn dm-close-btn" id="dm-close-thread-btn" aria-label="Close messages">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
            </button>
          </div>
        </header>

        <div class="dm-messages" id="dm-messages" role="log" aria-live="polite"></div>

        <footer class="dm-footer">
          <div class="dm-quick-actions">
            <button type="button" class="dm-chip-btn" id="dm-replay-btn">Replay</button>
            <button type="button" class="dm-chip-btn" id="dm-next-thread-btn">Next project</button>
            <button type="button" class="dm-chip-btn" id="dm-copy-email-btn">Copy email</button>
            <button type="button" class="dm-chip-btn" id="dm-open-inbox-btn">All threads</button>
          </div>
          <div class="dm-footer-label">Static pre-authored walkthrough</div>
        </footer>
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
    projects = data["projects"].get("items", [])
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    page_url = site_url + "projects/"
    display_name = profile.get("displayName", "Varun Dev Sharma")
    handle = profile.get("username", "varundevsharma")

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": f"Projects — {display_name}",
                "url": page_url,
                "description": "Projects ordered by product management and analytics value, each with a static case study page.",
                "author": {"@id": site_url + "#person"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": display_name, "item": site_url},
                    {"@type": "ListItem", "position": 2, "name": "Projects", "item": page_url},
                ],
            },
        ],
    }

    cards = []
    for idx, p in enumerate(projects, start=1):
        slug = p["slug"]
        cover = root_rel(p.get("coverImage", ""), "../")
        prob_html = f'<p class="proj-brief-line"><strong>Problem:</strong> {esc(p["problem"])}</p>' if p.get("problem") else ""
        chips = "".join(f'<span class="chip">{esc(s)}</span>' for s in (p.get("skills") or p.get("techStack") or [])[:5])
        featured_tag = '<span class="cs-featured-pill">Featured</span>' if p.get("slug") == "compost360" else ""
        cards.append(
            f'<article class="exp-card accent-{esc(theme_name(p.get("accentTheme"), "cobalt"))}">'
            f'<div class="exp-thumb"><img src="{esc(cover)}" alt="{esc(p.get("title", ""))}"></div>'
            f"<div>"
            f'<div class="exp-top"><div><h2 class="exp-role"><a class="cs-inline-link" href="./{esc(slug)}/">{idx}. {esc(p.get("title", ""))}</a> {featured_tag}</h2>'
            f'<div class="exp-org">{esc(p.get("category", ""))} · {esc(p.get("status", ""))}</div></div>'
            f'<span class="exp-date-pill">{esc(p.get("year", ""))}</span></div>'
            f'<p class="exp-summary">{esc(p.get("summary", ""))}</p>'
            f"{prob_html}"
            f'<div class="exp-bottom"><div class="chip-row">{chips}</div>'
            f'<a class="btn btn-ig-follow" href="./{esc(slug)}/">Read case study →</a></div>'
            f"</div></article>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Projects • {esc(display_name)} (@{esc(handle)})</title>
  <meta name="description" content="Product management, hardware + software, AI, and analytics case studies by {esc(display_name)}. Ordered by PM and analytics value.">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{esc(page_url)}">
  <link rel="icon" type="image/svg+xml" href="../assets/icons/favicon.svg">
  <link rel="alternate" type="text/plain" href="../llms.txt" title="LLM Discovery Guide">
  <link rel="alternate" type="text/plain" href="../llms-full.txt" title="Full Portfolio Context">
  <link rel="alternate" type="application/json" href="../data/projects.json" title="Projects JSON">
  <script type="application/ld+json">
  {json.dumps(ld, indent=2, ensure_ascii=False)}
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Inter:wght@400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../css/style.css">
</head>
<body>
{render_subpage_sidebar(profile, "../", "projects")}
  <div class="app-stage">
    <main class="page-shell cs-shell">
      <nav class="cs-breadcrumb" aria-label="Breadcrumb">
        <a href="../index.html">{esc(display_name)}</a>
        <span aria-hidden="true">/</span>
        <span>Projects</span>
      </nav>
      <header class="cs-hero cs-hero-compact">
        <h1>Projects</h1>
        <p class="cs-lead">Ordered by product management and analytics value. Every case study is pure static HTML readable without JavaScript, generated from <code>data/projects.json</code>.</p>
      </header>
      <section class="timeline-list" aria-label="Project list">
        {"".join(cards)}
      </section>
    </main>
    {render_footer(profile, "../")}
  </div>
</body>
</html>
"""


def generate_project_page(data: dict, idx: int) -> str:
    profile = data["profile"]
    projects = data["projects"].get("items", [])
    p = projects[idx]
    slug = p["slug"]
    site_url = profile.get("siteUrl", "https://thevee7.github.io/Portfolio/")
    page_url = f"{site_url}projects/{slug}/"
    display_name = profile.get("displayName", "Varun Dev Sharma")
    handle = profile.get("username", "varundevsharma")

    prev_proj = projects[idx - 1] if idx > 0 else None
    next_proj = projects[idx + 1] if idx + 1 < len(projects) else None

    media_items = p.get("media", [])
    hero_media = media_items[0] if media_items else {
        "src": p.get("coverImage", "./assets/images/project-01.svg"),
        "kind": "illustration",
        "alt": p.get("title", ""),
        "description": "",
    }
    hero_src = root_rel(hero_media["src"], "../../")
    hero_is_photo = hero_media.get("kind") == "photo"

    same_as = [
        u for u in [profile.get("website", {}).get("url"), profile.get("github", {}).get("url")] if u
    ]
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CreativeWork",
                "name": p.get("title", ""),
                "url": page_url,
                "description": p.get("summary") or p.get("caption", ""),
                "image": site_url + hero_media["src"].lstrip("./"),
                "keywords": p.get("skills") or p.get("techStack") or [],
                "author": {
                    "@type": "Person",
                    "@id": site_url + "#person",
                    "name": display_name,
                    "sameAs": same_as,
                },
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": display_name, "item": site_url},
                    {"@type": "ListItem", "position": 2, "name": "Projects", "item": site_url + "projects/"},
                    {"@type": "ListItem", "position": 3, "name": p.get("shortTitle", ""), "item": page_url},
                ],
            },
        ],
    }

    sections_html = []

    def add_text_section(title: str, text: str) -> None:
        if text and text.strip():
            sections_html.append(f'<section class="cs-section"><h2>{esc(title)}</h2><p>{esc(text)}</p></section>')

    def add_list_section(title: str, items: list[str]) -> None:
        clean = [x for x in (items or []) if x and str(x).strip()]
        if clean:
            li = "".join(f"<li>{esc(x)}</li>" for x in clean)
            sections_html.append(f'<section class="cs-section"><h2>{esc(title)}</h2><ul>{li}</ul></section>')

    # Only render sections that have verified data (leave unknown sections out)
    add_text_section("Goal", p.get("goal", ""))
    add_text_section("Problem", p.get("problem", ""))
    add_text_section("My role", p.get("role", ""))
    add_list_section("What I did", p.get("whatIDid", []))
    add_list_section("Result", p.get("result", []))
    if p.get("planned"):
        li = "".join(f"<li>{esc(x)}</li>" for x in p["planned"])
        sections_html.append(f'<section class="cs-section cs-section-planned"><h2>Planned (not yet built)</h2><ul>{li}</ul></section>')
    add_text_section("What I learned", p.get("whatILearned", ""))

    skills = p.get("skills") or p.get("techStack") or []
    if skills:
        chips = "".join(f'<span class="chip">{esc(s)}</span>' for s in skills)
        sections_html.append(f'<section class="cs-section"><h2>Skills</h2><div class="chip-row">{chips}</div></section>')

    proof_links = [pl for pl in p.get("proofLinks", []) if safe_url(pl.get("url"))]
    if proof_links:
        pl_html = "".join(
            f'<li><a class="cs-proof-link" href="{esc(safe_url(pl["url"]))}" target="_blank" rel="noopener noreferrer">{esc(pl["label"])} ↗</a></li>'
            for pl in proof_links
        )
        sections_html.append(f'<section class="cs-section"><h2>Proof links</h2><ul class="cs-proof-list">{pl_html}</ul></section>')

    # Explicit text descriptions for all media (images/videos)
    if media_items:
        media_li = []
        for m in media_items:
            kind_label = "Photograph" if m.get("kind") == "photo" else "Illustration"
            desc = m.get("description") or m.get("alt", "")
            media_li.append(f"<li><strong>{kind_label}:</strong> {esc(desc)}</li>")
        sections_html.append(
            f'<section class="cs-section"><h2>Media descriptions</h2><ul>{"".join(media_li)}</ul></section>'
        )

    featured_badge = '<span class="cs-featured-pill">Featured</span>' if slug == "compost360" else ""

    prev_link = (
        f'<a class="cs-pager-link" href="../{esc(prev_proj["slug"])}/"><span>← Previous</span><strong>{esc(prev_proj["shortTitle"])}</strong></a>'
        if prev_proj
        else '<a class="cs-pager-link" href="../"><span>← Directory</span><strong>All projects</strong></a>'
    )
    next_link = (
        f'<a class="cs-pager-link cs-pager-next" href="../{esc(next_proj["slug"])}/"><span>Next →</span><strong>{esc(next_proj["shortTitle"])}</strong></a>'
        if next_proj
        else '<a class="cs-pager-link cs-pager-next" href="../../index.html"><span>Back →</span><strong>Portfolio home</strong></a>'
    )

    conv_id = p.get("conversationId", "conv-intro")

    # Show hero media plus any additional real photos on the case-study page
    gallery_items = []
    seen_srcs: set[str] = set()
    for idx_m, m in enumerate(media_items):
        src_key = m.get("src", "")
        if not src_key or src_key in seen_srcs:
            continue
        if idx_m == 0 or m.get("kind") == "photo":
            seen_srcs.add(src_key)
            gallery_items.append(m)
    if not gallery_items:
        gallery_items = [hero_media]

    gallery_blocks = []
    for m in gallery_items:
        m_src = root_rel(m["src"], "../../")
        m_is_photo = m.get("kind") == "photo"
        m_cap = f'<figcaption>{esc(m.get("description", ""))}</figcaption>' if m.get("description") else ""
        cls = "cs-figure is-photo" if m_is_photo else "cs-figure"
        gallery_blocks.append(
            f'<figure class="{cls}">'
            f'<img src="{esc(m_src)}" alt="{esc(m.get("alt", p.get("title", "")))}" loading="lazy">'
            f"{m_cap}</figure>"
        )
    gallery_html = f'<div class="cs-gallery">{"".join(gallery_blocks)}</div>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(p.get("shortTitle", ""))} • Case Study • {esc(display_name)}</title>
  <meta name="description" content="{esc(p.get('summary') or p.get('caption', ''))}">
  <meta name="author" content="{esc(display_name)}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{esc(page_url)}">
  <link rel="icon" type="image/svg+xml" href="../../assets/icons/favicon.svg">
  <link rel="alternate" type="text/plain" href="../../llms.txt" title="LLM Discovery Guide">
  <link rel="alternate" type="text/plain" href="../../llms-full.txt" title="Full Portfolio Context">
  <link rel="alternate" type="application/json" href="../../data/projects.json" title="Projects JSON">
  <script type="application/ld+json">
  {json.dumps(ld, indent=2, ensure_ascii=False)}
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Inter:wght@400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../../css/style.css">
</head>
<body>
{render_subpage_sidebar(profile, "../../", "projects")}
  <div class="app-stage">
    <main class="page-shell cs-shell">
      <nav class="cs-breadcrumb" aria-label="Breadcrumb">
        <a href="../../index.html">{esc(display_name)}</a>
        <span aria-hidden="true">/</span>
        <a href="../">Projects</a>
        <span aria-hidden="true">/</span>
        <span>{esc(p.get("shortTitle", ""))}</span>
      </nav>

      <article class="cs-article">
        <header class="cs-hero">
          <div class="cs-meta-row">
            <span class="chip">{esc(p.get("category", ""))}</span>
            <span class="chip">{esc(p.get("year", ""))}</span>
            <span class="chip">{esc(p.get("status", ""))}</span>
            {featured_badge}
          </div>
          <h1>{esc(p.get("title", ""))}</h1>
          <p class="cs-lead">{esc(p.get("summary", ""))}</p>
          <div class="cs-hero-actions">
            <a class="btn btn-ig-follow" href="../../index.html#dm/{esc(quote(conv_id))}">Open DM walkthrough</a>
            <a class="btn btn-ig-secondary" href="../../index.html">Back to profile</a>
          </div>
        </header>

        {gallery_html}

        <div class="cs-sections">
          {"".join(sections_html)}
        </div>
      </article>

      <nav class="cs-pager" aria-label="Project navigation">
        {prev_link}
        {next_link}
      </nav>
    </main>
    {render_footer(profile, "../../")}
  </div>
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

> Static personal portfolio for **{display_name}** (`@{handle}`) — {profile.get('headline', '')}. Built for both humans (Instagram-style profile) and AI agents (complete raw HTML, per-project static pages, JSON source of truth, and plain-text context).

No JavaScript is required to read any page on this site.

## Recommended Agent Read Order

1. Read [llms-full.txt](llms-full.txt) for a complete, single-file plain-text summary of every role, project, degree, award, competition, and skill.
2. Open individual static case studies under [projects/](projects/) for Problem, My role, What I did, Result, Skills, Proof links, and image descriptions.
3. Fetch `data/*.json` whenever you need structured fields, dates, IDs, or cross-references.

## Project Case Studies (Ordered by PM & Analytics Value)

{proj_lines}

## Structured Data (Single Source of Truth)

- [Profile](data/profile.json): Identity, headline, short bio, email (`{profile.get('email', '')}`), LinkedIn, GitHub (`{profile.get('github', {}).get('url', '')}`), quick facts, and intro story slides (`portfolio.profile.v1`).
- [Experience](data/experience.json): {len(data['experience'].get('items', []))} roles — GradRight Inc. (Graddie), CuriousPi, Plantables®, Samvedna Development Society, The Helping App, Internshala, and NSS volunteering (`portfolio.experience.v1`).
- [Projects](data/projects.json): {len(projects)} projects ordered by PM & analytics value (`portfolio.projects.v1`).
- [Education](data/education.json): MBA & B.Voc at D.E.I., Agra, plus Advance Excel Modular Course (`portfolio.education.v1`).
- [Achievements](data/achievements.json): Director's Medal, MBA Top 5 in Batch, and volunteering (`portfolio.achievements.v1`).
- [Competitions](data/competitions.json): IIT Delhi SimXStrat Winner, SRCC National Finalist, AWE & DEI Poster Presentation (2nd Rank), Anveshna Regional Event (3rd Prize, ₹10,000), Cause 2025, and English Debate (`portfolio.competitions.v1`).
- [Skills](data/skills.json): Skills across Product & Strategy, Programming/AI & Tools, Analytics & Growth, and Core Competencies (`portfolio.skills.v1`).
- [Conversations](data/conversations.json): Static pre-authored DM walkthrough threads linked by `conversationId` — not a live AI chatbot (`portfolio.conversations.v1`).

## Key Visual Assets

- [Profile portrait](assets/images/profile-photo.jpg): Square portrait photograph (640×640).
- [Director's Medal — 44th Convocation](assets/images/directors-medal-2026.jpg): Stage photograph receiving the Director's Medal at D.E.I. 44th Convocation (04 Apr 2026).
- [Compost360 hardware prototype](assets/images/projects/compost360/compost360-device.jpg): Handheld photograph of the Compost360 enclosure labeled Cloud storage, Powered by Python, and Wifi Connectivity.
- [Anveshna Regional Event award photo](assets/images/anveshna-2025.jpg): Real stage photograph — 3rd Prize (₹10,000) cheque for Compost 360: Revolutionizing Waste Management (30 Jan 2025).
- [Anveshna 2025 press interview](assets/images/projects/compost360/anveshna-2025-interview.jpg): Media interview with GNS News, Vidhan Kesari, UP Super Fast News 24, and AIN.
- [Chess Lens icon](assets/images/projects/chess-lens/chess-lens-icon.jpg): 3D white pawn wearing black glasses on a dark green background.
- [Second Chance initiative poster](assets/images/projects/second-chance/second-chance-poster.jpg): Printed campus poster documenting the 5 pillars and Punar Nirman (5 bottles within 10 days) QR campaign.

## Crawler Metadata

- [sitemap.xml](sitemap.xml): XML sitemap indexing homepage, `projects/`, all {len(projects)} project case study pages, `llms.txt`, `llms-full.txt`, and all 8 JSON files.
- [robots.txt](robots.txt): Crawler directives allowing search and AI retrieval agents.
"""


def generate_llms_full_txt(data: dict) -> str:
    profile = data["profile"]
    lines = [
        f"# {profile.get('displayName', '')} — Portfolio (Full Context)",
        "",
        f"> {profile.get('headline', '')}",
        "",
        "## Contact & Profile",
        "",
        f"- Name: {profile.get('displayName', '')}",
        f"- Handle: `@{profile.get('username', '')}`",
        f"- Location: {profile.get('location', '')}",
        f"- Email: {profile.get('email', '')}",
        f"- LinkedIn: {profile.get('website', {}).get('url', '')}",
        f"- GitHub: {profile.get('github', {}).get('url', '')}",
        f"- Summary: {profile.get('summary', '')}",
        "",
        "## Experience",
        "",
    ]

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

    lines.extend(["", "## Projects (Ordered by PM & Analytics Value)", ""])
    for idx, p in enumerate(data["projects"].get("items", []), start=1):
        lines.append(f"### {idx}. {p.get('title', '')} (`{p.get('year', '')}` · {p.get('status', '')})")
        lines.append(f"- Page: `projects/{p['slug']}/`")
        if p.get("summary"):
            lines.append(f"- Summary: {p['summary']}")
        if p.get("goal"):
            lines.append(f"- Goal: {p['goal']}")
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
        if p.get("whatILearned"):
            lines.append(f"- What I learned: {p['whatILearned']}")
        skills = p.get("skills") or p.get("techStack") or []
        if skills:
            lines.append(f"- Skills: {', '.join(skills)}")
        for pl in p.get("proofLinks", []):
            lines.append(f"- Proof link: {pl['label']} — {pl['url']}")
        for m in p.get("media", []):
            kind_lbl = "Photograph" if m.get("kind") == "photo" else "Illustration"
            lines.append(f"- Media ({kind_lbl}): {m.get('description') or m.get('alt', '')}")
        lines.append("")

    lines.extend(["## Education & Certifications", ""])
    for idx, ed in enumerate(data["education"].get("items", []), start=1):
        lines.append(
            f"{idx}. **{ed.get('institution', '')}** — {ed.get('degree', '')} "
            f"(`{ed.get('startDate', '')} – {ed.get('endDate', '')}`) | {ed.get('grade', '')}"
        )
        if ed.get("highlights"):
            lines.append(f"   - {' · '.join(ed['highlights'])}")

    lines.extend(["", "## Honors, Awards & Competitions", ""])
    for a in data["achievements"].get("items", []):
        lines.append(f"- **{a.get('title', '')}** — {a.get('issuer', '')} (`{a.get('date', '')}`): {a.get('summary', '')}")
    for c in data["competitions"].get("items", []):
        lines.append(f"- **{c.get('placement', '')}** — {c.get('name', '')}, {c.get('organizer', '')} (`{c.get('date', '')}`): {c.get('summary', '')}")

    lines.extend(["", "## Skills", ""])
    for cat in data["skills"].get("categories", []):
        names = ", ".join(it.get("name", "") for it in cat.get("items", []))
        lines.append(f"- **{cat.get('name', '')}**: {names}")

    lines.extend([
        "",
        "## Structured Data Files",
        "",
        "- `data/profile.json`, `data/experience.json`, `data/projects.json`, `data/education.json`, `data/achievements.json`, `data/competitions.json`, `data/skills.json`, `data/conversations.json`",
        "",
    ])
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

    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    (PROJECTS_DIR / "index.html").write_text(generate_projects_index(data), encoding="utf-8")

    for idx, p in enumerate(data["projects"].get("items", [])):
        slug_dir = PROJECTS_DIR / p["slug"]
        slug_dir.mkdir(parents=True, exist_ok=True)
        (slug_dir / "index.html").write_text(generate_project_page(data, idx), encoding="utf-8")

    (ROOT / "llms.txt").write_text(generate_llms_txt(data), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(generate_llms_full_txt(data), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(generate_sitemap(data), encoding="utf-8")

    print(f"Built index.html, projects/index.html, {len(data['projects'].get('items', []))} project pages, llms.txt, llms-full.txt, sitemap.xml.")


if __name__ == "__main__":
    main()
