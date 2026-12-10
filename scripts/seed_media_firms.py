import json
import os
import re

MEDIA_COMPANIES = [
    # OTT, Broadcast & Entertainment Conglomerates
    "JioStar", "Disney Star", "Viacom18", "Sony Pictures Networks India", "Zee Entertainment",
    "Netflix", "Amazon Prime Video", "Amazon MGM Studios", "MUBI", "Lionsgate",
    "Warner Bros Discovery", "Paramount", "BBC Studios", "Banijay Asia", "Endemol Shine India",
    "Applause Entertainment", "T-Series", "Yash Raj Films", "Dharma Productions", "Red Chillies Entertainment",
    "Excel Entertainment", "Emmay Entertainment", "Balaji Telefilms", "Saregama", "Pocket Aces",
    "The Viral Fever", "TVF", "FilterCopy", "Dice Media", "Only Much Louder", "OML",
    # Digital Media, News & Content Publishers
    "Conde Nast India", "Hearst", "Vice Media", "BuzzFeed", "Group Nine", "Vox Media",
    "Inshorts", "Dailyhunt", "ShareChat", "Moj", "Pratilipi", "Kuku FM", "Pocket FM",
    "Times Internet", "NDTV", "India Today Group", "Network18", "HT Media", "The Quint",
    "Scroll", "Newslaundry", "The Ken", "The Morning Context", "YourStory", "Inc42",
    # Advertising, Creative, PR & Media Agencies
    "Ogilvy", "WPP", "Dentsu", "Publicis Groupe", "Leo Burnett", "BBDO", "DDB Mudra",
    "McCann Worldgroup", "Havas", "Interpublic Group", "IPG", "MullenLowe Lintas",
    "Schbang", "FoxyMoron", "Zoo Media", "Kinnect", "FCB Kinnect", "22feet Tribal Worldwide",
    "WATConsult", "iProspect", "GroupM", "Mindshare", "Wavemaker", "MediaCom", "EssenceMediacom",
    "Madison World", "Edelman", "Weber Shandwick", "MSLGroup", "Genesis BCW", "Adfactors PR",
    # Brand Studios, Gaming & Creator Economy
    "Zomato", "Swiggy", "Nykaa", "CRED", "Boat", "Mamaearth", "Honasa Consumer",
    "Unacademy", "UpGrad", "Krafton", "Nazara Technologies", "Games24x7", "Dream11", "MPL"
]

def generate_slugs(name):
    clean = re.sub(r'[^a-zA-Z0-9\s]', '', name.lower()).strip()
    compact = clean.replace(" ", "")
    hyphen = clean.replace(" ", "-")
    no_india = re.sub(r'\b(india|networks|entertainment|productions|group|groupe|media)\b', '', clean).strip()
    no_india_compact = no_india.replace(" ", "")
    slugs = list(dict.fromkeys([s for s in [compact, hyphen, no_india_compact] if len(s) >= 2]))
    return slugs

def main():
    os.makedirs("data", exist_ok=True)
    seeded = []
    for company in MEDIA_COMPANIES:
        seeded.append({
            "company": company,
            "candidate_slugs": generate_slugs(company)
        })
    with open("data/media_firms.json", "w", encoding="utf-8") as f:
        json.dump(seeded, f, indent=2)
    print(f"Seeded {len(seeded)} media, OTT, and agency companies.")

if __name__ == "__main__":
    main()
