import json
import os
import re

MEDIA_COMPANIES = [
    # Global & Indian OTT, Streaming, Film & Broadcast
    "JioStar", "Disney Star", "Viacom18", "Sony Pictures Networks India", "Zee Entertainment",
    "Netflix", "Amazon Prime Video", "Amazon MGM Studios", "MUBI", "Lionsgate",
    "Warner Bros Discovery", "Paramount", "BBC Studios", "Discovery", "National Geographic",
    "NBCUniversal", "AMC Networks", "A24", "Neon", "Crunchyroll", "Plex", "Roku", "Vimeo",
    "Applause Entertainment", "Banijay Asia", "Endemol Shine India", "Fremantle", "All3Media",
    "Vice Media", "Vice Studios", "Sikhya Entertainment", "Roy Kapur Films", "Excel Entertainment",
    "Dharma Productions", "Dharmatic Entertainment", "Red Chillies Entertainment", "Yash Raj Films",
    "Emmay Entertainment", "Clean Slate Filmz", "Tiger Baby", "Junglee Pictures", "RSVP Movies",
    "Balaji Telefilms", "T-Series", "Saregama", "Tips Industries", "Shemaroo", "Eros International",
    "Pocket Aces", "The Viral Fever", "TVF", "FilterCopy", "Dice Media", "Only Much Louder",
    "OML", "Supari Studios", "Kulfi Collective", "Arré", "Terribly Tiny Tales", "Culture Machine",
    # Audio, Music & Podcast Platforms
    "Spotify", "Audible", "Pocket FM", "Kuku FM", "Pratilipi", "IVM Podcasts", "Headfone",
    "JioSaavn", "Gaana", "Wynk", "SoundCloud", "Bandcamp", "Epidemic Sound", "Artlist",
    # News, Digital Media, Publishing & Journalism
    "Conde Nast", "Conde Nast India", "Hearst", "BuzzFeed", "Vox Media", "Vice",
    "The Quint", "Scroll", "Newslaundry", "The Ken", "The Morning Context", "The Caravan",
    "Mint", "NDTV", "India Today Group", "Network18", "Times Internet", "HT Media",
    "The Hindu", "Indian Express", "Business Standard", "Moneycontrol", "CNBC TV18",
    "Inshorts", "Dailyhunt", "ShareChat", "Moj", "YourStory", "Inc42", "Entrackr",
    "Brut", "Brut India", " VICE", "Thomson Reuters", "Bloomberg", "Financial Times",
    "The Economist", "Forbes", "Fortune", "Business Insider", "Insider", "TechCrunch",
    "The Verge", "Polygon", "IGN", "Fandom", "Medium", "Substack", "Ghost",
    # Advertising, Creative, PR & Media Agencies
    "Ogilvy", "WPP", "Dentsu", "Publicis Groupe", "Publicis Sapient", "Leo Burnett", "BBDO",
    "DDB Mudra", "McCann Worldgroup", "Havas", "MullenLowe Lintas", "IPG", "Mediabrands",
    "Tilt Brand Solutions", "Talented", "Schbang", "FoxyMoron", "Zoo Media", "Kinnect",
    "FCB Kinnect", "FCB India", "22feet Tribal Worldwide", "WATConsult", "iProspect",
    "GroupM", "Mindshare", "Wavemaker", "EssenceMediacom", "Madison World", "Wunderman Thompson",
    "VML", "AKQA", "R/GA", "Huge", "MediaMonks", "Monks", "Jellyfish", "Dept",
    "Edelman", "Weber Shandwick", "MSLGroup", "Genesis BCW", "Burson", "Adfactors PR",
    "FleishmanHillard", "Ketchum", "Golin", "Ogilvy PR", "Avian WE", "20:20 MSL",
    # Creator Economy, Design Tools, AdTech & Gaming Media
    "YouTube", "Meta", "ByteDance", "TikTok", "Snap", "Pinterest", "Reddit", "Discord", "Twitch",
    "Canva", "Figma", "Adobe", "Shutterstock", "Getty Images", "Envato", "Unsplash",
    "InMobi", "Glance", "Taboola", "Outbrain", "The Trade Desk", "PubMatic", "Criteo",
    "Cvent", "Sprinklr", "Hootsuite", "Buffer", "Sprout Social", "Khoros",
    "Krafton", "Nazara Technologies", "Games24x7", "Dream11", "MPL", "WinZO", "Zupee",
    "Ubisoft", "Electronic Arts", "EA", "Zynga", "Scopely", "Supercell", "Riot Games",
    # Consumer Brand Content Studios (High-Volume Media & Creative Teams)
    "Zomato", "Eternal", "Swiggy", "Blinkit", "Zepto", "Nykaa", "CRED", "Boat",
    "Honasa Consumer", "Mamaearth", "Sugar Cosmetics", "Lenskart", "Myntra", "Flipkart",
    "Meesho", "PhonePe", "Paytm", "Razorpay", "Groww", "Zerodha", "Unacademy", "UpGrad",
    "PhysicsWallah", "Duolingo", "Coursera", "Udemy", "Airbnb", "Uber", "Ola"
]

def generate_slugs(name):
    clean = re.sub(r'[^a-zA-Z0-9\s]', '', name.lower()).strip()
    compact = clean.replace(" ", "")
    hyphen = clean.replace(" ", "-")
    base = re.sub(
        r'\b(india|networks|entertainment|productions|studios|films|group|groupe|media|technologies|consumer)\b',
        '',
        clean
    ).strip()
    base_compact = base.replace(" ", "")
    base_hyphen = base.replace(" ", "-")

    candidates = [
        compact,
        hyphen,
        base_compact,
        base_hyphen,
        f"{base_compact}india" if base_compact else "",
        f"{base_hyphen}-india" if base_hyphen else "",
        f"{base_compact}in" if base_compact else "",
        f"{base_hyphen}-in" if base_hyphen else "",
        f"{base_compact}hq" if base_compact else "",
    ]
    return list(dict.fromkeys([s for s in candidates if len(s) >= 2]))

def main():
    os.makedirs("data", exist_ok=True)
    seen_companies = set()
    seeded = []
    for raw in MEDIA_COMPANIES:
        company = raw.strip()
        if company.lower() in seen_companies:
            continue
        seen_companies.add(company.lower())
        seeded.append({
            "company": company,
            "candidate_slugs": generate_slugs(company)
        })
    with open("data/media_firms.json", "w", encoding="utf-8") as f:
        json.dump(seeded, f, indent=2)
    print(f"Seeded {len(seeded)} media, OTT, agency, and brand-studio companies.")

if __name__ == "__main__":
    main()
