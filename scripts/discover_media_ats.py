import json
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; MediaLeadBot/1.0)"}
TIMEOUT = 8

def check_slug(company, slug):
    checks = [
        ("greenhouse", f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"),
        ("lever", f"https://api.lever.co/v0/postings/{slug}?mode=json"),
        ("ashby", f"https://api.ashbyhq.com/posting-api/job-board/{slug}"),
        ("workable", f"https://apply.workable.com/api/v1/widget/accounts/{slug}"),
        ("smartrecruiters", f"https://api.smartrecruiters.com/v1/companies/{slug}/postings"),
        ("bamboohr", f"https://{slug}.bamboohr.com/careers/list"),
        ("recruitee", f"https://{slug}.recruitee.com/api/offers"),
        ("breezyhr", f"https://{slug}.breezy.hr/json"),
        ("teamtailor", f"https://{slug}.teamtailor.com/jobs.json"),
    ]
    found = []
    for ats, url in checks:
        try:
            r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            if r.status_code != 200:
                continue
            # BambooHR redirects nonexistent tenants to bamboohr.com HTML with 200
            if ats == "bamboohr" and "application/json" not in r.headers.get("Content-Type", ""):
                continue

            data = r.json()
            has_jobs = False
            if ats == "greenhouse" and data.get("jobs"):
                has_jobs = True
            elif ats == "lever" and isinstance(data, list) and len(data) > 0:
                has_jobs = True
            elif ats == "ashby" and data.get("jobs"):
                has_jobs = True
            elif ats == "workable" and data.get("jobs"):
                has_jobs = True
            elif ats == "smartrecruiters" and data.get("content"):
                has_jobs = True
            elif ats == "bamboohr" and data.get("result"):
                has_jobs = True
            elif ats == "recruitee" and data.get("offers"):
                has_jobs = True
            elif ats == "breezyhr" and isinstance(data, list) and len(data) > 0:
                has_jobs = True
            elif ats == "teamtailor" and data.get("jobs"):
                has_jobs = True

            if has_jobs:
                found.append({"company": company, "ats": ats, "slug": slug, "url": url})
        except Exception:
            continue
    return found

def main():
    with open("data/media_firms.json", "r", encoding="utf-8") as f:
        firms = json.load(f)

    tasks = [(item["company"], slug) for item in firms for slug in item["candidate_slugs"]]

    discovered = []
    seen = set()
    with ThreadPoolExecutor(max_workers=25) as executor:
        futures = {executor.submit(check_slug, c, s): (c, s) for c, s in tasks}
        for future in as_completed(futures):
            for res in future.result():
                key = (res["ats"], res["slug"])
                if key not in seen:
                    seen.add(key)
                    discovered.append(res)

    with open("data/ats_endpoints.json", "w", encoding="utf-8") as f:
        json.dump(discovered, f, indent=2)
    print(f"Discovered {len(discovered)} active ATS endpoints across 9 ATS platforms.")

if __name__ == "__main__":
    main()
