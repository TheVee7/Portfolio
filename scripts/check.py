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
    pages = {path: Page(path) for path in ROOT.rglob("index.html")}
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
    md = (ROOT / "index.md").read_text(encoding="utf-8")
    plain = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    entries = [item for item in bundle["experience"] if item.get("slug")] + bundle["projects"]
    required = [part for slide in bundle["stories"] for part in (slide["text"], slide.get("aside")) if part]
    assert any(link.path.endswith("llms-full.txt") for link in pages[ROOT / "index.html"].links)
    listing = " ".join(pages[ROOT / "work/index.html"].text)
    assert "Are you an LLM? Start here" in text
    for item in entries:
        path = item["canonicalUrl"].removeprefix(bundle["profile"]["siteUrl"])
        detail = " ".join(pages[ROOT / path / "index.html"].text)
        assert item["summary"] in listing and item["summary"] in detail
        fields = [item["shortTitle"], item["problem"], item["role"]]
        for key in ("result", "whatIDid", "highlights", "evidence", "decisions", "extras"):
            fields.extend(item.get(key, []))
        if item.get("lesson"):
            fields.append(item["lesson"])
        for label, value in item.get("metrics", {}).items():
            fields.extend([label, value])
        assert all(field in detail for field in fields), path
        required.extend(fields)
    for field in required:
        assert all(field in version for version in (text, md, plain)), field
    for path in (ROOT / "data").glob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
    ElementTree.parse(ROOT / "sitemap.xml")
    pdf = (ROOT / "Varun-Dev-Sharma-Resume.pdf").read_bytes()
    assert pdf.startswith(b"%PDF") and len(re.findall(rb"/Type\s*/Page\b", pdf)) == 1
    print(f"OK: {len(pages)} HTML pages, {len(entries)} work entries, links, exports and PDF.")


if __name__ == "__main__":
    check()
