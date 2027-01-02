"""Build the public static portfolio. Run python scripts/build.py."""
import argparse
import json
import re
from html import escape as h
from pathlib import Path
from urllib.parse import quote

from resume import generate_resume_json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SOURCES = ("profile", "experience", "projects", "stories", "education",
           "achievements", "competitions", "skills")
data = {k: json.loads((DATA / f"{k}.json").read_text(encoding="utf-8")) for k in SOURCES}
profile = data["profile"]
name, site, email = profile["displayName"], profile["siteUrl"], profile["email"]
linkedin, github = profile["website"]["url"], profile["github"]["url"]
slides = data["stories"]["slides"]
roles = data["experience"]["items"]
internships = [r for r in roles if r["countedInExperience"]]
projects = data["projects"]["items"]
entries = {item["slug"]: item for item in internships + projects}
featured = [entries[slug] for slug in ("gradright", "chess-lens", "curiouspi")]
remaining = [item for item in entries.values() if item not in featured]
work = featured + remaining
pdf = "Varun-Dev-Sharma-Resume.pdf"


def write(file, content, *, encoding="utf-8"):
    path = ROOT / file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(line.rstrip() for line in content.strip().splitlines()) + "\n", encoding=encoding)


def as_json(value):
    return json.dumps(value, indent=2, ensure_ascii=False)


def path_for(item):
    base = "work" if item in internships else "projects"
    return f"{base}/{item['slug']}/"


def dates(item):
    return item.get("year") or f"{item['startDate']} – {item['endDate']}"


def link(url, label):
    return f'<a class="link" href="{h(url)}">{h(label)} <span aria-hidden="true">↗</span></a>'


def proof(item):
    if item.get("link"):
        return [{"label": "Company on LinkedIn", "url": item["link"]}]
    return item.get("proofLinks", [])


def sections(item):
    """Keep the same section order and evidence in every public format."""
    rows = [
        ("The problem", [item["problem"]]),
        ("My role", [item["role"]]),
        (item.get("workHeading", "What I built"), item.get("highlights") or item["whatIDid"]),
        (item.get("metricsHeading", "The numbers"), item.get("metrics")),
        (item.get("evidenceHeading", "Data"), item.get("evidence")),
        (item.get("decisionHeading", "Key decisions"), item.get("decisions")),
        (item.get("resultHeading", "Outcome"), item.get("result")),
        ("What I learned", [item["lesson"]] if item.get("lesson") else None),
        ("Extras", item.get("extras")),
    ]
    return [(heading, content) for heading, content in rows if content]


def validate():
    if not 1 <= len(slides) <= 7 or any(not 10 <= len(s["text"].split()) <= 20 for s in slides):
        raise ValueError("Use 1–7 slides with 10–20 words each")
    ids = set()
    for group in SOURCES:
        for record in data[group].get("items", []):
            if record["id"] in ids:
                raise ValueError(f"Duplicate ID {record['id']}")
            ids.add(record["id"])
    slugs = set()
    for item in work:
        slug = item["slug"]
        if slug in slugs or not re.fullmatch("[a-z0-9-]+", slug):
            raise ValueError(f"Invalid or duplicate slug {slug}")
        slugs.add(slug)
        if not item.get("outcomeLine"):
            raise ValueError(f"Missing outcome for {slug}")
        for title, lines in sections(item):
            if not all(lines) or (isinstance(lines, dict) and not all(lines.values())):
                raise ValueError(f"{slug} is missing {title}")
        for ref in proof(item):
            if not ref["url"].startswith("https://"):
                raise ValueError(f"Invalid proof link for {slug}")
    for src in re.findall(r'"(\./assets/[^"]+)"', as_json(data)):
        if not (ROOT / src).is_file():
            raise ValueError(f"Missing asset {src}")


def icon(key):
    paths = {
        "play": '<path d="M5 3v18l15-9Z" fill="currentColor" stroke="none"/>',
        "arrow": '<path d="M3 12h17m-7-7 7 7-7 7"/>',
        "up": '<path d="M5 19 19 5M6 5h13v13"/>',
        "down": '<path d="M12 2v13m-5-5 5 5 5-5M4 16v5h16v-5"/>',
        "close": '<path d="M5 5l14 14M19 5 5 19"/>',
        "menu": '<path d="M2 6h20M2 12h20M2 18h20"/>',
    }
    return f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">{paths[key]}</svg>'


def document_head(path, title, schema, description=None):
    root = "../" * path.count("/") or "./"
    clean = h(description or profile["summary"])
    home = not path
    if path != "llms.html":
        stylesheet = f'<link rel="stylesheet" href="{root}css/style.css">'
        profile_link = f'<link rel="alternate" type="text/html" title="Complete profile" href="{root}llms.html">'
    else:
        stylesheet = profile_link = ""
    verification = '\n  <meta name="google-site-verification" content="ZlgjjXDEqUTOeEYl9gBoo7s-CA_JqIEXYgzNgac6bZI" />' if home else ""
    extra = '<script defer src="./js/stories.js"></script>' if home else ""
    scripts = "" if path == "llms.html" else f'<script defer src="{root}js/app.js"></script>' + extra
    structured = as_json({"@context": "https://schema.org", **schema}).replace("<", r"\u003c")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{h(title)} · {h(name)}</title>
  <meta name="description" content="{clean}">{verification}
  <meta name="theme-color" content="#faf9f4">
  <meta property="og:title" content="{h(title)} · {h(name)}">
  <meta property="og:description" content="{clean}">
  <meta property="og:image" content="{site}{profile['avatar'][2:]}">
  <meta property="og:url" content="{site}{path}">
  <link rel="canonical" href="{site}{path}">
  <link rel="icon" href="{root}assets/icons/favicon.svg">
  <link rel="alternate" type="text/markdown" href="./index.md">
  {profile_link}
  <link rel="alternate" type="text/plain" title="Complete profile" href="{root}llms-full.txt">
  <link rel="alternate" type="application/json" href="{root}data/portfolio.json">
  {stylesheet}
  <script type="application/ld+json">{structured}</script>
  {scripts}
</head>"""


def page(path, title, content, schema, description=None, home=False):
    root = "../" * path.count("/") or "./"

    def current(slug):
        return 'aria-current="page"' if path == slug else ""

    chip = f'<a class="ai" type="text/plain" href="{root}llms-full.txt">&gt;_ for LLMs</a>'
    viewer = f'''<dialog class="story" aria-label="My story">
      <button type="button" class="close" aria-label="Close story">{icon('close')}</button>
    </dialog>''' if home else ""
    return f"""{document_head(path, title, schema, description)}
<body class="{'home' if home else 'inside'}">
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
  <header>
    <a class="brand" href="{root}"><img width="34" height="34" src="{root}assets/icons/favicon.svg" alt="">{name}</a>
    <button id="menu" aria-label="Menu" aria-controls="nav" aria-expanded="false">{icon('menu')}</button>
    <nav id="nav" aria-label="Main">
      <a href="{root}work/" {current('work/')}>Work</a>
      <a href="{root}about/" {current('about/')}>About</a>
      {chip}
      <a class="resume" href="{root}{pdf}" download>Resume {icon('down')}</a>
    </nav>
    <a class="button dark" href="mailto:{email}">Let’s talk {icon('up')}</a>
  </header>
  <main id="main">{content}</main>
  <footer>
    <div class="email">
      <a href="mailto:{email}">{email}</a>
      <button class="copy enhanced" type="button" aria-live="polite">Copy</button>
    </div>
    <div class="social">{link(linkedin, 'LinkedIn')}{link(github, 'GitHub')}{chip}</div>
  </footer>
</div>
{viewer}
</body>
</html>"""


def computer(message):
    return f"""
      <div class="machine" aria-hidden="true">
        <img src="./assets/icons/computer.svg" width="544" height="456" alt="">
        <span class="terminal">{h(message)}</span>
      </div>"""


def story():
    art = {
        "portrait": f'<img src="{profile["avatar"]}" alt="Varun Dev Sharma">',
        "experience": '<div class="duration"><b>~20</b> months</div>',
        "build": '<img src="./assets/icons/research.svg" alt="">',
        "effort": '<img src="./assets/icons/effort.svg" alt="">',
        "award": '<img src="./assets/images/iit-delhi-2026.jpg" alt="Varun at IIT Delhi">',
        "chess": '<div class="board"><span aria-hidden="true">♞</span><small>AI off</small></div>',
        "computer": computer("Ship what\nmatters."),
    }
    frames = []
    for slide in slides:
        key = slide["art"]
        aside = f'<p class="aside">{h(slide["aside"])}</p>' if slide.get("aside") else ""
        frames.append(f"""
        <section class="slide slide-{key}" data-seconds="{slide.get('seconds', 10)}">
          <div><h2>{h(slide['text'])}</h2>{aside}</div>
          <div class="art">{art[key]}</div>
        </section>""")
    return f"""
    <details class="story" id="story">
      <summary class="button primary">{icon('play')} Play my story</summary>
      <div class="deck" id="story-deck">
        <div class="progress" aria-hidden="true">{'<i></i>' * len(slides)}</div>
        <div class="toolbar">
          <a href="./work/">Skip to work →</a>
          <button id="sound" class="enhanced" aria-pressed="true">Sound on</button>
          <button id="pause" class="enhanced">Pause</button>
        </div>
        <div class="frames" role="group" aria-live="polite">
          {"".join(frames)}
          <button class="zone left" aria-label="Previous slide"></button>
          <button class="zone right" aria-label="Next slide"></button>
        </div>
        <div class="controls">
          <span class="counter" role="status"></span>
          <span class="hint" hidden>Tap left to go back · Tap right to continue</span>
          <div class="finish">
            <a href="mailto:{email}">Get in touch ↗</a>
            <a class="button primary" href="./work/">Explore my work →</a>
          </div>
        </div>
      </div>
    </details>"""


def render_sections(item, level):
    rows = []
    for heading, lines in sections(item):
        if isinstance(lines, dict):
            figures = "".join(f"<div><dt>{h(label)}</dt><dd>{h(value)}</dd></div>"
                              for label, value in lines.items())
            body = f'<dl class="figures">{figures}</dl>'
        else:
            body = "<div>" + "".join(f"<p>{h(line)}</p>" for line in lines) + "</div>"
        rows.append(f'<section class="point"><{level}>{h(heading)}</{level}>{body}</section>')
    return "\n".join(rows)


def case_media(item, root):
    if item["slug"] == "gradright":
        steps = ("User needs", "Possible features", "Feasibility check", "First version")
        return ('<ol class="flow">' +
                "".join(f"<li>{step}</li>" for step in steps) + "</ol>")
    images = item.get("media", [])
    if not images:
        if item['slug'] == 'plantables':
            return f'<img class="case-art" src="{root}assets/icons/effort.svg" alt="">'
        return ""
    return '<div class="pictures">' + "".join(
        f'<a href="{root}{m["src"][2:]}"><img src="{root}{m["src"][2:]}" alt="{h(m["alt"])}"></a>'
        for m in images) + '</div>'


def render_case(item, root):
    tags = " · ".join(item.get("skills", []))
    links = "".join(link(x["url"], x["label"]) for x in proof(item))
    period = dates(item) if item in internships else f"{dates(item)} · {item['status']}"
    return f"""
    <div class="case-intro">
      <div>
      <h1 class="case-title">{h(item['shortTitle'])}</h1>
      <p class="lead">{h(item['summary'])}</p>
      <p class="outcome">{h(item['outcomeLine'])}</p>
      <p class="meta">{h(period)}</p>
      {f'<div class="proof">{links}</div>' if links else ''}
      </div>
      {case_media(item, root)}
    </div>
    {render_sections(item, "h2")}
    {f'<p class="meta">{h(tags)}</p>' if tags else ''}"""


def about_groups():
    groups = {}
    groups["Education"] = [(x["degree"], f'{x["institution"]} · {dates(x)} · {x["grade"]}', "") for x in data["education"]["items"]]
    groups["Skills"] = [(x["name"], ", ".join(x["items"]), "") for x in data["skills"]["groups"]]
    awards = {
        x["id"]: (x["title"], f'{x["issuer"]} · {x["date"]}. {x.get("detail") or x["summary"]}', x.get("image"))
        for x in data["achievements"]["items"] if x["category"] != "Volunteering"
    }
    awards.update({
        x["id"]: (x["placement"] + " · " + x["name"], f'{x["organizer"]} · {x["date"]}. {x["summary"]}', x["image"])
        for x in data["competitions"]["items"]
    })
    highlights = [awards.pop(key) for key in ("comp-01", "ach-01", "comp-04")]
    groups["Recognition"] = highlights + list(awards.values())
    groups["Other experience"] = [(x["role"], f'{x["organization"]} · {dates(x)}. {x["summary"]}', "") for x in roles if x not in internships]
    return groups


def render_about(root):
    def paragraph(record):
        title, desc, photo = record
        image_link = link(root + photo[2:], "Photo") if photo else ""
        return f"<p><strong>{h(title)}</strong><br>{h(desc)} {image_link}</p>"

    rows = []
    groups = about_groups()
    for label in ("Skills", "Recognition", "Education", "Other experience"):
        group = groups[label]
        if label == "Skills":
            skills = "".join(f'<a href="{root}{path_for(entries[slug])}">{h(skill)}</a>'
                             for skill, slug in data["skills"]["examples"].items())
            text = f'<div class="skills">{skills}</div>'
        elif label == "Recognition":
            text = "".join(map(paragraph, group[:3]))
            text += f"""<details class="more-awards">
              <summary><span>Show all</span><span>Show less</span></summary>
              {''.join(map(paragraph, group[3:]))}
            </details>"""
        else:
            text = "".join(map(paragraph, group))
        rows.append(f'<section class="point"><h2>{label}</h2><div>{text}</div></section>')
    return f"""<article class="reading about">
    <div class="bio">
      <img src="{root}{profile['avatar'][2:]}" alt="{h(name)}" width="640" height="640">
      <div>
        <h1>{h(name)}</h1>
        <p class="lead">Roles I’m exploring · {h(' / '.join(profile['roles']))}</p>
        <p>Based in {h(profile['location'])}. I’m especially interested in startups.</p>
        <p>{h(profile['about'])}</p>
      </div>
    </div>
    {''.join(rows)}
    <div class="proof">{link(linkedin, 'LinkedIn and certificates')}{link(root + pdf, 'Resume PDF')}</div>
    </article>"""


def home(profile_html):
    return f"""
  <div class="hero">
    <div class="pitch">
      <h1>{h(profile['brandLine'])} <em>{h(profile['tagline'])}</em></h1>
      <p class="intro">{h(profile['summary'])}</p>
      <div class="actions">
        {story()}
        <a href="./work/" class="button">Explore my work {icon('arrow')}</a>
      </div>
    </div>
    <a class="computer" href="#story-deck" aria-label="Play Varun’s story">{computer('Welcome!')}</a>
  </div>
  <section id="complete-profile" aria-label="Complete profile" hidden>
    {profile_html}
  </section>"""


def profile_entry(item):
    context = [item.get("organization") or item.get("category"), item.get("location"),
               dates(item), item["status"]]
    meta = " · ".join(h(value) for value in context if value)
    skills = ", ".join(item.get("skills", []))
    sources = [(x["url"], x["label"]) for x in proof(item)]
    sources.extend((x["src"], x["description"]) for x in item.get("media", []))
    links = "".join(f'<li><a href="{h(url)}">{h(label)}</a></li>' for url, label in sources)
    return f"""
    <article id="{h(item['slug'])}">
      <h3><a href="./{path_for(item)}">{h(item['shortTitle'])}</a></h3>
      <p class="meta">{meta}</p>
      <p>{h(item['summary'])}</p>
      <p>{h(item['outcomeLine'])}</p>
      {render_sections(item, "h4")}
      {f'<p><strong>Skills</strong> · {h(skills)}</p>' if skills else ''}
      {f'<ul>{links}</ul>' if links else ''}
    </article>"""


def profile_content():
    """Shared HTML for the homepage source and the standalone profile."""
    story_text = "".join(f"<p>{h(part)}</p>" for slide in slides
                         for part in (slide["text"], slide.get("aside")) if part)
    groups = {"My story": story_text}
    for heading, items in (("Internships", internships), ("Projects", projects)):
        groups[heading] = "".join(profile_entry(item) for item in items)
    for label, group in about_groups().items():
        rows = []
        for title, desc, photo in group:
            photo_link = link(photo, "Photo") if photo else ""
            rows.append(f'<li><strong>{h(title)}</strong><br>{h(desc)} {photo_link}</li>')
        groups[label] = "<ul>" + "".join(rows) + "</ul>"

    body = []
    for label, content in groups.items():
        anchor = label.lower().replace(" ", "-")
        body.append(f'<section id="{anchor}"><h2>{label}</h2>{content}</section>')

    return f"""<p>{h(profile['brandLine'])} {h(profile['tagline'])}</p>
    <p>{h(profile['summary'])}</p>
    <p>{h(profile['about'])}</p>
    <p>Based in {h(profile['location'])}. I’m especially interested in startups.</p>
    <p><strong>Roles I’m exploring</strong> · {h(' / '.join(profile['roles']))}</p>
    <address>
      <a href="./">Portfolio</a>
      <a href="mailto:{h(email)}">{h(email)}</a>
      <a href="{h(linkedin)}">LinkedIn</a>
      <a href="{h(github)}">GitHub</a>
      <a href="./{pdf}" download>Resume PDF</a>
    </address>
    {''.join(body)}"""


def full_profile(schema, profile_html):
    return f"""{document_head("llms.html", "Complete profile", schema)}
<body>
  <main id="main">
    <h1>{h(name)}</h1>
    {profile_html}
  </main>
</body>
</html>"""


def work_card(item):
    category = "internships" if item in internships else "projects"
    title = f'<h2>{h(item["shortTitle"])}</h2>'
    summary = f'<p>{h(item["summary"])}</p>'
    if item in featured:
        image = f'<img class="cover" src="../{item["coverImage"][2:]}" alt="">' if item.get("coverImage") else ""
        body = f"""{image}
          <div class="card-copy">
            <div class="card-title">{title}{icon('arrow')}</div>
            {summary}
            <p class="outcome">{h(item['outcomeLine'])}</p>
          </div>"""
    else:
        period = f'<span class="period">{h(dates(item))}</span>' if item in internships else ""
        body = f"<div>{title}{period}</div>{summary}{icon('arrow')}"
    return f"""<li data-kind="{category}" class="item-{item['slug']}">
        <a href="../{path_for(item)}">{body}</a>
      </li>"""


def work_page():
    return f"""<div class="reading work">
    <h1>Here’s what I’ve worked on.</h1>
    <div class="filters enhanced">
      <button data-show="all" aria-pressed="true">All work</button>
      <button data-show="internships" aria-pressed="false">Internships</button>
      <button data-show="projects" aria-pressed="false">Projects</button>
      <span class="sr-only" role="status">{len(work)} entries</span>
    </div>
    <ul class="featured">{''.join(work_card(x) for x in featured)}</ul>
    <ul class="worklist">{''.join(work_card(x) for x in remaining)}</ul>
    </div>"""


def projects_redirect():
    target = "../work/?show=projects"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta http-equiv="refresh" content="0; url={target}">
  <link rel="canonical" href="{site}work/?show=projects">
  <title>Projects · {h(name)}</title>
</head>
<body><a href="{target}">View projects</a></body>
</html>"""


def case_page(item, i):
    siblings = []
    if i:
        prev = work[i - 1]
        siblings.append(f'<a href="../../{path_for(prev)}">← {h(prev["shortTitle"])}</a>')
    if i + 1 < len(work):
        nxt = work[i + 1]
        siblings.append(f'<a href="../../{path_for(nxt)}">{h(nxt["shortTitle"])} →</a>')
    return f"""<article class="reading case case-{item['slug']}">
    <div class="crumb"><a href="../../work/">← All work</a><small>{i+1:02} / {len(work):02}</small></div>
    {render_case(item, '../../')}
    <a class="button primary" href="mailto:{email}?subject={quote('About ' + item['shortTitle'], safe='')}">Ask me about this {icon('up')}</a>
    <nav class="pager" aria-label="More work">{''.join(siblings)}</nav>
    </article>"""


def markdown(item):
    context = " · ".join(x for x in (item.get("organization") or item.get("category"), item.get("location")) if x)
    out = [f"## {item['shortTitle']}", context,
           f"{dates(item)} · {item['status']}", site + path_for(item), item["summary"], item["outcomeLine"]]
    for heading, lines in sections(item):
        if isinstance(lines, dict):
            lines = [f"{value} {label}" for label, value in lines.items()]
        out.extend(["### " + heading, *lines])
    out.extend(f'{x["label"]} — {x["url"]}' for x in proof(item))
    if item.get("skills"):
        out.append("Skills · " + ", ".join(item["skills"]))
    for m in item.get("media", []):
        out.append(f'{m["description"]} {site}{m["src"][2:]}')
    return "\n\n".join(out)


def biography():
    out = ["## About", profile["about"], profile["location"], "Interested in startups and these roles in India",
           ", ".join(profile["roles"])]
    for heading, group in about_groups().items():
        out.append("### " + heading)
        for title, text, photo in group:
            out.append(f"{title} — {text}" + (f" {site}{photo[2:]}" if photo else ""))
    return "\n\n".join(out)


def resume_page():
    def row(title, period, text):
        return f'<section><h3>{h(title)} <time>{h(period)}</time></h3><p>{h(text)}</p></section>'
    entries = "".join(row(x["organization"] + " · " + x["role"], dates(x),
                          " ".join(x.get("highlights", [x["summary"]]))) for x in internships)
    selected = "".join(row(x["shortTitle"], dates(x), x["summary"] + " " + x.get("resumeHighlight", x["result"][0])) for x in projects[:3])
    edu = "".join(row(x["degree"], dates(x), x["institution"] + " · " + x["grade"]) for x in data["education"]["items"][:2])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{name} · Resume</title><link rel="stylesheet" href="../css/resume.css"></head>
    <body><main><h1>{name}</h1><p><a href="mailto:{email}">{email}</a> · <a href="{site}">Portfolio</a> · <a href="{linkedin}">LinkedIn</a> · <a href="{github}">GitHub</a> · Agra, India</p>
    <p>{h(profile["summary"])}</p>
    <h2>Internships</h2>{entries}
    <h2>Selected projects</h2>{selected}
    <h2>Education</h2>{edu}
    <h2>Skills and recognition</h2><p>User research · AI evaluation · Prompt engineering · APIs · SQL · Python · Power BI · ML</p>
    <p>Winner, SimXStrat case competition at IIT Delhi (TRYST ’26) · Third prize, Anveshna regional</p>
    </main></body></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-resume", action="store_true", help="Also regenerate the separate résumé sources")
    options = parser.parse_args()
    validate()
    person = {"@type": "Person", "@id": site + "#varun", "name": name, "url": site,
              "image": site + profile["avatar"][2:], "email": email, "sameAs": [linkedin, github],
              "description": profile["summary"], "knowsAbout": [skill for g in data["skills"]["groups"] for skill in g["items"]]}
    schema = {"@type": "ProfilePage", "mainEntity": person, "dateModified": profile["lastUpdated"]}
    urls = ["", "llms.html", "work/", "about/"]
    listing = {"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": x["shortTitle"], "url": site + path_for(x)}
        for i, x in enumerate(work, 1)]}
    schema["hasPart"] = listing
    write("work/index.html", page("work/", "Work", work_page(), listing))
    write("work/index.md", "\n\n".join(markdown(x) for x in work))
    write("projects/index.html", projects_redirect())
    write("projects/index.md", "\n\n".join(markdown(x) for x in projects))
    profile_html = profile_content()
    write("index.html", page("", "Product, AI & analytics", home(profile_html), schema, home=True))
    write("about/index.html", page("about/", "About", render_about("../"), schema))
    write("about/index.md", biography())
    write("llms.html", full_profile(schema, profile_html))
    for i, item in enumerate(work):
        path = path_for(item)
        urls.append(path)
        structured = {"@type": "Article" if item in internships else "CreativeWork",
                      "name": item["shortTitle"], "author": person, "url": site + path, "description": item["summary"]}
        if item.get("operatingSystem"):
            structured.update({"@type": "SoftwareApplication", "operatingSystem": item["operatingSystem"],
                               "applicationCategory": item["applicationCategory"], "downloadUrl": item["downloadUrl"]})
        write(path + "index.html", page(path, item["shortTitle"], case_page(item, i), structured, item["summary"]))
        write(path + "index.md", markdown(item))

    intro = [f"# {name}", profile["brandLine"] + " " + profile["tagline"], profile["summary"], email, site, linkedin, github, "Resume PDF — " + site + pdf]
    complete = "\n\n".join([*intro, "## My story", *(part for slide in slides for part in (slide["text"], slide.get("aside")) if part), *(markdown(x) for x in work), biography()])
    write("index.md", complete)
    plain = re.sub(r"^## (.+)$", r"\1\n" + "─" * 32, complete, flags=re.M)
    # Browsers can assume Windows-1252 when a text/plain host omits the charset.
    write("llms-full.txt", re.sub(r"^#+ ", "", plain, flags=re.M), encoding="utf-8-sig")
    write("llms.txt", "\n".join([f"# {name}", "", "> " + profile["summary"], "", "## Portfolio",
        *(f"- [{title}]({site}{slug})" for title, slug in [
            ("Complete profile (plain text)", "llms-full.txt"), ("Homepage", ""),
            ("Complete profile (HTML)", "llms.html"), ("Markdown", "index.md"),
            ("Structured profile", "data/portfolio.json"), ("JSON Resume", "data/resume.json"),
            ("PDF resume", pdf), ("About", "about/")]), "", "## Work",
        *(f"- [{x['shortTitle']}]({site}{path_for(x)})" for x in work)]))
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"  <url><loc>{site}{path}</loc></url>\n" for path in urls) + "</urlset>")
    bundle = {"_meta": {"schema": "portfolio.bundle.v2", "generatedBy": "scripts/build.py", "lastUpdated": profile["lastUpdated"]}}
    for k, d in data.items():
        bundle[k] = d.get("items", d.get("slides", {key: val for key, val in d.items() if key != "_meta"}))
    for item in work:
        item["canonicalUrl"] = site + path_for(item)
    write("data/portfolio.json", as_json(bundle))
    if options.with_resume:
        write("data/resume.json", as_json(generate_resume_json(data)))
        write("resume/index.html", resume_page())
    print(f"Built {len(urls)} portfolio pages and public exports.")


if __name__ == "__main__":
    main()
