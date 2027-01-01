"""JSON Resume export from the public portfolio records."""
import re

def skill_groups(data: dict) -> list[dict]:
    return [{"name": g["name"], "keywords": g["items"]} for g in data["skills"]["groups"]]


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
            "username": profile["website"]["url"].rstrip("/").split("/")[-1],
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

        highlights = _dedupe_list(list(e.get("highlights", [])) + list(e.get("result", [])))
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

    skills = skill_groups(data)

    projects = []
    for p in data["projects"].get("items", []):
        start_iso, end_iso = parse_project_dates(p.get("year"))
        highlights = _dedupe_list(
            list(p.get("whatIDid", []))
            + list(p.get("result", []))
            + [p["lesson"]]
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
