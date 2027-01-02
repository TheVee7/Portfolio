"""Offline checks for generated HTML and public exports."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.text = []
        self.path = path
        self.script = False
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if info.get("id") == "complete-profile":
            assert "hidden" in info
        if tag == "a" and info.get("class") == "ai":
            assert (self.path.parent / info["href"]).resolve() == ROOT / "llms-full.txt"
            assert "download" not in info
        if self.path.name == "llms.html":
            assert tag != "style" and "style" not in info
            assert "stylesheet" not in info.get("rel", "").split()
            if tag == "script":
                assert info.get("type") == "application/ld+json" and "src" not in info
        if tag == "script":
            self.script = True
        if "id" in info:
            assert info["id"] not in self.ids, (self.path, info["id"])
            self.ids.add(info["id"])
        for key in ("href", "src"):
            if key in info:
                self.links.append(urlsplit(info[key]))

    def handle_endtag(self, tag):
        if tag == "script":
            self.script = False

    def handle_data(self, text):
        if self.script:
            if text.strip():
                json.loads(text)
        else:
            self.text.append(text)


def check():
    pages = {path: Page(path) for path in ROOT.rglob("*.html")}
    for path, page in pages.items():
        for link in page.links:
            if link.scheme:
                assert link.scheme in ("https", "mailto"), link
                continue
            target = (path.parent / link.path).resolve() if link.path else path
            if target.is_dir():
                target /= "index.html"
            assert target.is_file(), (path, target)
            if link.fragment:
                assert link.fragment in pages[target].ids, (path, link)
    bundle = json.loads((ROOT / "data/portfolio.json").read_text(encoding="utf-8"))
    text = " ".join(pages[ROOT / "index.html"].text)
    full = " ".join(pages[ROOT / "llms.html"].text)
    md = (ROOT / "index.md").read_text(encoding="utf-8")
    plain = (ROOT / "llms-full.txt").read_text(encoding="utf-8-sig")
    entries = [item for item in bundle["experience"] if item.get("slug")] + bundle["projects"]
    required = [part for slide in bundle["stories"] for part in (slide["text"], slide.get("aside")) if part]
    homepage = pages[ROOT / "index.html"]
    assert "complete-profile" in homepage.ids
    assert all(item["slug"] in homepage.ids for item in entries)
    assert any(link.path == "./llms-full.txt" for link in homepage.links)
    assert any(link.path == "./llms.html" for link in pages[ROOT / "index.html"].links)
    assert bundle["profile"]["siteUrl"] + "llms.html" in (ROOT / "llms.txt").read_text(encoding="utf-8")
    for field in ("displayName", "summary", "about", "email", "location"):
        required.append(bundle["profile"][field])
    for group in bundle["skills"]["groups"]:
        required.extend(group["items"])
    for item in bundle["education"]:
        required.extend([item["degree"], item["institution"]])
    listing = " ".join(pages[ROOT / "work/index.html"].text)
    assert ">_ for LLMs" in text
    assert "Are you an LLM?" not in text
    assert 'content="0; url=../work/?show=projects"' in (ROOT / "projects/index.html").read_text(encoding="utf-8")
    assert "Show all" in pages[ROOT / "about/index.html"].text
    assert 'data-seconds="14"' in (ROOT / "index.html").read_text(encoding="utf-8")
    for path, page in pages.items():
        if "nav" in page.ids:
            assert ">_ for LLMs" in page.text and "Copy" in page.text, path
            assert bundle["profile"]["email"] in page.text, path
    examples = json.loads((ROOT / "data/skills.json").read_text(encoding="utf-8"))["examples"]
    assert len(examples) == 12
    for label, slug in examples.items():
        assert label in pages[ROOT / "about/index.html"].text
        assert slug in homepage.ids
    for item in entries:
        path = item["canonicalUrl"].removeprefix(bundle["profile"]["siteUrl"])
        detail = " ".join(pages[ROOT / path / "index.html"].text)
        assert item["summary"] in listing and item["summary"] in detail
        if item["slug"] in ("gradright", "chess-lens", "curiouspi"):
            assert item["outcomeLine"] in listing
        fields = [item["outcomeLine"], item["shortTitle"], item["summary"], item["problem"], item["role"]]
        for key in ("result", "whatIDid", "highlights", "evidence", "decisions", "extras"):
            fields.extend(item.get(key, []))
        if item.get("lesson"):
            fields.append(item["lesson"])
        for label, value in item.get("metrics", {}).items():
            fields.extend([label, value])
        assert all(field in detail for field in fields), path
        required.extend(fields)
    for field in required:
        assert all(field in version for version in (text, full, md, plain)), field
    for path in (ROOT / "data").glob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
    ElementTree.parse(ROOT / "sitemap.xml")
    pdf = (ROOT / "Varun-Dev-Sharma-Resume.pdf").read_bytes()
    assert pdf.startswith(b"%PDF") and len(re.findall(rb"/Type\s*/Page\b", pdf)) == 1
    print(f"OK: {len(pages)} HTML pages, {len(entries)} work entries, links, exports and PDF.")


if __name__ == "__main__":
    check()
