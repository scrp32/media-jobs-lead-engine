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
        ("smartrecruiters", f"https://api.smartrecruiters.com/v1/companies/{slug}/postings")
    ]
    found = []
    for ats, url in checks:
        try:
            r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            if r.status_code == 200:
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
                if has_jobs:
                    found.append({"company": company, "ats": ats, "slug": slug, "url": url})
        except Exception:
            continue
    return found

def main():
    with open("data/media_firms.json", "r", encoding="utf-8") as f:
        firms = json.load(f)

    tasks = []
    for item in firms:
        for slug in item["candidate_slugs"]:
            tasks.append((item["company"], slug))

    discovered = []
    seen = set()
    with ThreadPoolExecutor(max_workers=15) as executor:
        futures = {executor.submit(check_slug, c, s): (c, s) for c, s in tasks}
        for future in as_completed(futures):
            results = future.result()
            for res in results:
                key = (res["ats"], res["slug"])
                if key not in seen:
                    seen.add(key)
                    discovered.append(res)

    with open("data/ats_endpoints.json", "w", encoding="utf-8") as f:
        json.dump(discovered, f, indent=2)
    print(f"Discovered {len(discovered)} active ATS endpoints.")

if __name__ == "__main__":
    main()
