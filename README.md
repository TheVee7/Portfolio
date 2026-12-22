# Static Instagram-Inspired Portfolio (Memphis Edition)

A lightweight, playful personal portfolio website styled like an **Instagram profile** with colorful **Memphis Design** aesthetics. Built strictly with **HTML5, CSS3, Vanilla JavaScript, and JSON** — no frameworks, bundlers, Node.js, or backend required.

All profile text, projects, stories, and DM walkthroughs are powered by JSON files inside `data/` using **placeholder content** so you can customize everything without touching layout code.

## Features

- **Instagram-style profile homepage** — circular story-ring avatar, handle, verified-style badge, bio, dynamic stats (auto-computed from JSON), social links, and status sticker.
- **Horizontally scrollable story highlights** — full-screen vertical story viewer with segmented progress bars, pause/resume, tap zones, keyboard arrows (`←` / `→` / `Space` / `Esc`), touch swipe, seen-ring tracking, and colorful Memphis slide themes.
- **Posts grid & project modal** — responsive Instagram-style square grid, carousel badges, category filter pills, split detail modal, interactive like/bookmark/share states, and prev/next navigation.
- **Instagram-inspired DM interface** — clicking **More details** in any story, post, or card opens a pre-authored conversation thread with sequential message reveal, typing indicator, rich message cards/metrics/chips/links, inbox switcher, and back navigation. *(Static JSON walkthroughs — not an AI chatbot.)*
- **Agent-friendly data layer** — structured JSON datasets plus `llms.txt`, `llms-full.txt`, `robots.txt`, and `sitemap.xml`.
- **GitHub Pages subdirectory ready** — strictly relative paths (`./`) and hash-based URLs (`#tab/...`, `#story/...`, `#post/...`, `#dm/...`).

## Folder Structure

```text
├── index.html
├── llms.txt
├── llms-full.txt
├── robots.txt
├── sitemap.xml
├── README.md
├── css/
│   └── style.css
├── js/
│   ├── data.js
│   ├── stories.js
│   ├── messages.js
│   └── app.js
├── data/
│   ├── profile.json
│   ├── experience.json
│   ├── projects.json
│   ├── education.json
│   ├── achievements.json
│   ├── competitions.json
│   ├── skills.json
│   └── conversations.json
└── assets/
    ├── images/
    ├── icons/
    └── fonts/
```

## Deploy to GitHub Pages

1. Create a new repository on GitHub (for example, `portfolio`, or `<your-username>.github.io` for a root user site).
2. Upload all files and folders in this directory to the root of the repository (so `index.html` is at the top level) and commit them to the `main` branch.
3. On GitHub, open **Settings → Pages**.
4. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
5. Choose branch **`main`** and folder **`/ (root)`**, then click **Save**.
6. Wait ~1 minute and visit your published site:
   - Project site: `https://<your-username>.github.io/<repo-name>/`
   - User site: `https://<your-username>.github.io/`

## Customizing Your Content

1. **Edit the JSON files in `data/`** — replace every bracketed placeholder (`[...]`), `@yourhandle`, and `example.com` link with your real details.
   - To remove the yellow "Template preview" banner, set `"placeholder": false` inside `data/profile.json` → `_meta`.
   - Keep image paths relative (e.g., `./assets/images/your-photo.jpg`).
2. **Swap the visual artwork** — replace or add images in `assets/images/` (square 1:1 images work best for the avatar, highlight covers, and posts grid).
3. **Update discovery files before publishing**:
   - Replace `https://username.github.io/repository-name/` in `robots.txt` and `sitemap.xml` with your live GitHub Pages URL.
   - Keep `llms.txt` and `llms-full.txt` aligned with your updated JSON content.
4. **Fonts (optional)** — by default `index.html` loads Google Fonts (`Bricolage Grotesque`, `Plus Jakarta Sans`, `Space Mono`) with system fallbacks. See `assets/fonts/README.md` if you want to self-host `.woff2` files instead.

## Preview Locally

Because browsers block `fetch()` for local JSON files opened via `file://`, use any quick static server while editing locally:

- **Python**: `python -m http.server 8000` (then open `http://localhost:8000`)
- **VS Code**: install the *Live Server* extension and click **Go Live**
