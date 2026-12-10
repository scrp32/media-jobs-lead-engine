import json
import requests
import pandas as pd
from datetime import datetime, timezone

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; MediaLeadBot/1.0)"}

MEDIA_KEYWORDS = [
    # Production, Film, OTT & Video
    "producer", "executive producer", "line producer", "creative producer", "supervising producer",
    "series producer", "segment producer", "post producer", "post-production", "production",
    "showrunner", "director", "creative director", "art director", "film", "documentary",
    "non-fiction", "video", "youtube", "ott", "streaming", "studio", "entertainment",
    "cinematographer", "videographer", "motion", "animation", "vfx", "colorist", "casting",
    # Content, Commissioning, Editorial & Audio
    "content", "commissioning", "programming", "acquisitions", "development", "editorial",
    "editor", "managing editor", "commissioning editor", "copywriter", "copy ", "script",
    "screenwriter", "writer", "storyteller", "narrative", "journalist", "correspondent",
    "anchor", "podcast", "audio", "sound", "music", "licensing", "localization", "subtitling",
    # Brand, Marketing, Comms, PR & Partnerships
    "branded content", "brand", "campaign", "creative", "communications", "comms",
    "public relations", "pr ", "media", "social media", "community", "talent", "creator",
    "influencer", "artist", "partnerships", "sponsorship", "events", "experiential",
    "marketing", "storytelling", "cultural", "audience", "growth content", "merchandising"
]

EXCLUDE_KEYWORDS = [
    "software engineer", "backend", "frontend", "full stack", "fullstack", "devops", "sre",
    "data engineer", "data scientist", "machine learning", "ios", "android", "security engineer",
    "qa engineer", "accountant", "tax", "payroll", "chartered accountant", "site reliability",
    "cloud architect", "database", "network engineer", "supply chain", "warehouse", "delivery partner",
    "fleet", "rider", "pharmacist", "nurse", "clinical", "mechanical engineer", "electrical engineer"
]

INDIA_LOCATIONS = [
    "india", "mumbai", "bombay", "delhi", "new delhi", "gurgaon", "gurugram", "noida", "ncr",
    "bengaluru", "bangalore", "hyderabad", "chennai", "pune", "kolkata", "ahmedabad", "jaipur", "chandigarh"
]

REMOTE_KEYWORDS = ["remote", "apac", "asia", "anywhere", "work from home", "wfh", "distributed"]

def classify_role(title, location):
    t = title.lower()
    loc = (location or "").lower()

    if any(ex in t for ex in EXCLUDE_KEYWORDS):
        return None
    if not any(kw in t for kw in MEDIA_KEYWORDS):
        return None

    if any(city in loc for city in INDIA_LOCATIONS):
        return "Tier 1 - India Media Hub"
    if any(rem in loc for rem in REMOTE_KEYWORDS):
        return "Tier 2 - Remote / APAC Media"
    # Keep roles with blank/flexible/hybrid/global locations instead of dropping them
    if not loc.strip() or any(k in loc for k in ["hybrid", "global", "flexible", "multiple", "worldwide"]):
        return "Tier 3 - Global / Hybrid"
    return None

def detect_seniority(title):
    t = title.lower()
    if any(k in t for k in ["vp", "vice president", "head of", "head,", "executive producer", "creative director", "managing editor", "showrunner", "chief", "general manager", "director"]):
        return "Leadership / Head / Director"
    if any(k in t for k in ["senior", "sr.", "sr ", "lead", "manager", "supervising", "principal"]):
        return "Senior / Manager"
    if any(k in t for k in ["intern", "trainee", "junior", "jr.", "assistant", "coordinator"]):
        return "Entry / Associate"
    return "Mid-Level / Specialist"

def categorize_track(title):
    t = title.lower()
    if any(k in t for k in ["producer", "production", "film", "documentary", "non-fiction", "showrunner", "post-production", "post producer", "studio", "video", "casting", "motion"]):
        return "Film, OTT & Video Production"
    if any(k in t for k in ["commissioning", "programming", "acquisitions", "development", "content strategy", "content lead", "content head", "localization"]):
        return "Content Strategy, Commissioning & Programming"
    if any(k in t for k in ["creative director", "art director", "copywriter", "copy ", "campaign", "branded content", "creative", "brand", "marketing"]):
        return "Creative, Brand & Campaigns"
    if any(k in t for k in ["editorial", "editor", "script", "screenwriter", "writer", "journalist", "correspondent", "storyteller", "narrative", "podcast", "audio", "sound"]):
        return "Editorial, Writing & Audio/Podcast"
    if any(k in t for k in ["pr ", "public relations", "communications", "comms", "media", "talent", "creator", "influencer", "social", "licensing", "partnerships", "events"]):
        return "PR, Comms & Talent/Partnerships"
    return "General Media & Content"

def fetch_jobs(endpoint):
    ats = endpoint["ats"]
    url = endpoint["url"]
    company = endpoint["company"]
    slug = endpoint["slug"]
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
                    "ats": ats,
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
                    "ats": ats,
                })
        elif ats == "ashby":
            for j in data.get("jobs", []):
                rows.append({
                    "company": company,
                    "title": j.get("title", ""),
                    "location": j.get("location", ""),
                    "department": j.get("department", ""),
                    "url": j.get("jobUrl", ""),
                    "ats": ats,
                })
        elif ats == "workable":
            for j in data.get("jobs", []):
                rows.append({
                    "company": company,
                    "title": j.get("title", ""),
                    "location": f"{j.get('city', '')} {j.get('country', '')}".strip(),
                    "department": j.get("department", ""),
                    "url": j.get("url", ""),
                    "ats": ats,
                })
        elif ats == "smartrecruiters":
            for j in data.get("content", []):
                loc = j.get("location", {})
                rows.append({
                    "company": company,
                    "title": j.get("name", ""),
                    "location": f"{loc.get('city', '')} {loc.get('country', '')}".strip(),
                    "department": j.get("department", {}).get("label", ""),
                    "url": f"https://jobs.smartrecruiters.com/{slug}/{j.get('id', '')}",
                    "ats": ats,
                })
        elif ats == "bamboohr":
            for j in data.get("result", []):
                loc = j.get("location", {}) or {}
                loc_str = f"{loc.get('city', '')} {loc.get('country', '')}".strip() or j.get("locationType", "")
                rows.append({
                    "company": company,
                    "title": j.get("jobOpeningName", ""),
                    "location": loc_str,
                    "department": j.get("departmentLabel", ""),
                    "url": f"https://{slug}.bamboohr.com/careers/{j.get('id', '')}",
                    "ats": ats,
                })
        elif ats == "recruitee":
            for j in data.get("offers", []):
                rows.append({
                    "company": company,
                    "title": j.get("title", ""),
                    "location": f"{j.get('city', '')} {j.get('country', '')}".strip(),
                    "department": j.get("department", ""),
                    "url": j.get("careers_url", ""),
                    "ats": ats,
                })
        elif ats == "breezyhr":
            for j in data:
                loc = j.get("location", {}) or {}
                rows.append({
                    "company": company,
                    "title": j.get("name", ""),
                    "location": loc.get("name", ""),
                    "department": j.get("department", ""),
                    "url": j.get("url", ""),
                    "ats": ats,
                })
        elif ats == "teamtailor":
            for j in data.get("jobs", []):
                locs = j.get("locations") or []
                loc_str = ", ".join([l.get("name", "") for l in locs if isinstance(l, dict)])
                rows.append({
                    "company": company,
                    "title": j.get("title", ""),
                    "location": loc_str,
                    "department": (j.get("department") or {}).get("name", "") if isinstance(j.get("department"), dict) else "",
                    "url": j.get("apply_url") or j.get("url", ""),
                    "ats": ats,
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
        for job in fetch_jobs(ep):
            tier = classify_role(job["title"], job["location"])
            if tier:
                job["tier"] = tier
                job["track"] = categorize_track(job["title"])
                job["seniority"] = detect_seniority(job["title"])
                job["scraped_at"] = scraped_at
                all_leads.append(job)

    df = pd.DataFrame(all_leads)
    if not df.empty:
        df.drop_duplicates(subset=["company", "title", "location"], inplace=True)
        df.sort_values(by=["tier", "seniority", "company", "title"], inplace=True)
    else:
        df = pd.DataFrame(
            columns=["company", "title", "track", "seniority", "tier", "location", "department", "ats", "url", "scraped_at"]
        )

    df.to_csv("data/media_leads.csv", index=False)
    print(f"Saved {len(df)} media leads across {df['company'].nunique() if not df.empty else 0} companies.")

if __name__ == "__main__":
    main()
