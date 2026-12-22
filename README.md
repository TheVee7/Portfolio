# Varun Dev Sharma — Portfolio

Static, Instagram-inspired personal portfolio for **Varun Dev Sharma** (`@varundevsharma`), built to serve both human visitors and AI agents with zero JavaScript required to read any page.

- **Live site (GitHub Pages):** https://thevee7.github.io/Portfolio/
- **Single source of truth:** `data/*.json`
- **Local generator (no runtime build tools):** `python scripts/build.py`

## How It Works

1. Edit JSON files inside `data/` (`profile.json`, `experience.json`, `projects.json`, `education.json`, `achievements.json`, `competitions.json`, `skills.json`, `conversations.json`).
2. Run `python scripts/build.py` (Python 3 standard library only) to regenerate:
   - `index.html` (all profile, project, experience, skills, education, honor, and agent-index content pre-rendered in raw HTML, with `Person` JSON-LD)
   - `projects/index.html` and all 8 static case-study pages (`projects/<slug>/index.html`)
   - `llms.txt`, `llms-full.txt`, and `sitemap.xml`
3. Commit and push to `main`. GitHub Pages serves pure static HTML, CSS, vanilla JS, and JSON with zero server-side build step.

## With JS Off vs. JS On

- **JS disabled:** All sections on `index.html` and every `projects/<slug>/` case study render visibly and completely.
- **JS enabled:** The exact Instagram-style tabbed profile activates — project tiles open the popup modal (with a **Full case study →** link and **More details in DM →**), plus the Search drawer, 3D Story Viewer, and guided DM walkthroughs.

## Folder Structure

```text
├── index.html
├── llms.txt
├── llms-full.txt
├── robots.txt
├── sitemap.xml
├── projects/
│   ├── index.html
│   ├── curiouspi/index.html
│   ├── compost360/index.html
│   ├── chess-lens/index.html
│   ├── data-analytics/index.html
│   ├── the-helping-app/index.html
│   ├── bambeats/index.html
│   ├── second-chance/index.html
│   └── motion-ai/index.html
├── scripts/
│   └── build.py
├── css/
│   └── style.css
├── js/
│   ├── data.js
│   ├── stories.js
│   ├── messages.js
│   └── app.js
├── data/
│   └── *.json
└── assets/
    ├── images/
    ├── icons/
    └── fonts/
```

## Preview Locally

Because browsers block `fetch()` for local JSON files over `file://`, use a static server when testing JS interactions:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000`.
