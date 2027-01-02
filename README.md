# Varun Dev Sharma · Portfolio

Static HTML on GitHub Pages. JavaScript enhances the seven-slide introduction, navigation, filtering and story controls. The initial homepage HTML contains the complete public profile in a hidden section. Everyone receives the same markup.

## Updating content

1. Edit the public records in `data/`. The sources are profile, experience, projects, stories, education, achievements, competitions and skills. All these files can be served as-is. Keep private notes, internal screenshots and unpublished product details out of the repository.
2. Run `python -B scripts/build.py` with Python 3.10 or newer. It generates HTML and Markdown, the sitemap, plain text and `data/portfolio.json`. The résumé files are preserved by default.
3. Preview with `python -m http.server 8137 --bind 127.0.0.1` and open [the homepage](http://127.0.0.1:8137/).
4. Only when intentionally refreshing the résumé, run `python -B scripts/build.py --with-resume` to regenerate its JSON and HTML, then open [the print version](http://127.0.0.1:8137/resume/) in Chrome and save to PDF with A4 paper, default margins, scale 100% and headers and footers off. Replace `Varun-Dev-Sharma-Resume.pdf` in the site root. Check the result fits on one page.
5. Run `python -B scripts/check.py` to check local links, complete HTML, structured data and exports.

## Routes

- `/` has a short introduction, `#story` and a link to `llms-full.txt`. The story supports left and right taps, swipes, arrows, space to pause, and Escape to exit. Each slide advances after ten seconds except the last. Reduced motion starts paused.
- `/work/` includes the internships and all projects. The URL query stores the selected category. List order follows the data files.
- `/work/<slug>/` has the internship pages.
- `/projects/` and `/projects/<slug>/` retain the original project paths.
- `/about/` lists education, skills, awards and other experience.

## Public exports

The v2 bundle replaces social posts, messages and separate highlight decks with one story and the same work records used in the HTML. Projects and internships carry canonical URLs. The downloadable JSON Resume remains a separate export. “Are you an LLM? Start here” opens the complete plain-text profile at `llms-full.txt`. The same public records are embedded in the homepage HTML and available as expanded HTML at `llms.html`. Both are linked from the HTML head and `llms.txt` for readers that skip hidden sections. Markdown and JSON remain available.

Typefaces are bundled locally with their licenses. No npm dependencies or external services are required at runtime.
