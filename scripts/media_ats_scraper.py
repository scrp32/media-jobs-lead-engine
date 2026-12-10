import json
import requests
import pandas as pd
from datetime import datetime, timezone

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; MediaLeadBot/1.0)"}

MEDIA_KEYWORDS = [
    "producer", "executive producer", "line producer", "creative producer", "content",
    "editorial", "editor", "video", "film", "director", "showrunner", "script",
    "screenwriter", "copywriter", "creative director", "art director", "branded content",
    "communications", "public relations", "pr ", "media", "campaign", "social media",
    "youtube", "ott", "streaming", "podcast", "audio", "post-production", "production",
    "talent", "creator", "influencer", "programming", "commissioning", "acquisitions",
    "storyteller", "journalist", "anchor", "studio", "entertainment", "music", "licensing"
]

EXCLUDE_KEYWORDS = [
    "software engineer", "backend", "frontend", "devops", "sre", "data engineer",
    "machine learning", "ios", "android", "security engineer", "accountant", "tax", "payroll"
]

INDIA_LOCATIONS = [
    "india", "mumbai", "bombay", "delhi", "gurgaon", "gurugram", "noida", "ncr",
    "bengaluru", "bangalore", "hyderabad", "chennai", "pune", "kolkata"
]

REMOTE_KEYWORDS = ["remote", "apac", "anywhere", "work from home", "wfh"]

def classify_role(title, location):
    t = title.lower()
    loc = (location or "").lower()

    if any(ex in t for ex in EXCLUDE_KEYWORDS):
        return None
    if not any(kw in t for kw in MEDIA_KEYWORDS):
        return None

    is_india = any(city in loc for city in INDIA_LOCATIONS)
    is_remote = any(rem in loc for rem in REMOTE_KEYWORDS)

    if is_india:
        return "Tier 1 - India Media Hub"
    elif is_remote:
        return "Tier 2 - Remote / APAC Media"
    return None

def categorize_track(title):
    t = title.lower()
    if any(k in t for k in ["producer", "production", "film", "showrunner", "commissioning", "acquisitions", "ott", "post-production"]):
        return "Film, OTT & Video Production"
    if any(k in t for k in ["creative director", "art director", "copywriter", "campaign", "branded content", "creative"]):
        return "Creative & Branded Content"
    if any(k in t for k in ["editorial", "editor", "script", "screenwriter", "journalist", "storyteller", "programming"]):
        return "Editorial, Writing & Programming"
    if any(k in t for k in ["pr ", "public relations", "communications", "media", "talent", "creator", "influencer", "social"]):
        return "PR, Comms & Talent/Social"
    return "General Media & Content"

def fetch_jobs(endpoint):
    ats = endpoint["ats"]
    url = endpoint["url"]
    company = endpoint["company"]
    rows = []

    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return rows
        data = r.json()

        if ats == "greenhouse":
            for j in data.get("jobs", []):
                rows.append({
                    "company": company,
                    "title": j.get("title", ""),
                    "location": j.get("location", {}).get("name", ""),
                    "department": (j.get("departments") or [{}])[0].get("name", ""),
                    "url": j.get("absolute_url", ""),
                    "ats": ats
                })
        elif ats == "lever":
            for j in data:
                cats = j.get("categories", {})
                rows.append({
                    "company": company,
                    "title": j.get("text", ""),
                    "location": cats.get("location", ""),
                    "department": cats.get("team", ""),
                    "url": j.get("hostedUrl", ""),
                    "ats": ats
                })
        elif ats == "ashby":
            for j in data.get("jobs", []):
                rows.append({
                    "company": company,
                    "title": j.get("title", ""),
                    "location": j.get("location", ""),
                    "department": j.get("department", ""),
                    "url": j.get("jobUrl", ""),
                    "ats": ats
                })
        elif ats == "workable":
            for j in data.get("jobs", []):
                rows.append({
                    "company": company,
                    "title": j.get("title", ""),
                    "location": f"{j.get('city', '')} {j.get('country', '')}".strip(),
                    "department": j.get("department", ""),
                    "url": j.get("url", ""),
                    "ats": ats
                })
        elif ats == "smartrecruiters":
            for j in data.get("content", []):
                loc = j.get("location", {})
                rows.append({
                    "company": company,
                    "title": j.get("name", ""),
                    "location": f"{loc.get('city', '')} {loc.get('country', '')}".strip(),
                    "department": j.get("department", {}).get("label", ""),
                    "url": f"https://jobs.smartrecruiters.com/{endpoint['slug']}/{j.get('id', '')}",
                    "ats": ats
                })
    except Exception:
        pass
    return rows

def main():
    with open("data/ats_endpoints.json", "r", encoding="utf-8") as f:
        endpoints = json.load(f)

    all_leads = []
    scraped_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    for ep in endpoints:
        raw_jobs = fetch_jobs(ep)
        for job in raw_jobs:
            tier = classify_role(job["title"], job["location"])
            if tier:
                job["tier"] = tier
                job["track"] = categorize_track(job["title"])
                job["scraped_at"] = scraped_at
                all_leads.append(job)

    df = pd.DataFrame(all_leads)
    if not df.empty:
        df.drop_duplicates(subset=["company", "title", "location"], inplace=True)
        df.sort_values(by=["tier", "company", "title"], inplace=True)
    else:
        df = pd.DataFrame(columns=["company", "title", "track", "tier", "location", "department", "ats", "url", "scraped_at"])

    df.to_csv("data/media_leads.csv", index=False)
    print(f"Saved {len(df)} media leads.")

if __name__ == "__main__":
    main()
