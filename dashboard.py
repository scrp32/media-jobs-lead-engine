import io
import pandas as pd
import streamlit as st
from github import Github

st.set_page_config(page_title="Media & Content Lead Engine", page_icon="🎬", layout="wide")

st.title("🎬 Media, OTT & Creative Lead Engine")
st.caption("Automated multi-ATS tracker for Production, Editorial, Branded Content, PR & Creative roles across India & APAC.")

# GitHub Configuration
with st.sidebar:
    st.header("⚙️ GitHub Sync & Controls")
    token = st.secrets.get("GITHUB_TOKEN", "") or st.text_input("GitHub PAT", type="password")
    repo_name = st.secrets.get("GITHUB_REPO", "") or st.text_input("Repo (owner/repo)", placeholder="karantyagi/media-jobs-lead-engine")

    if token and repo_name:
        try:
            g = Github(token)
            repo = g.get_repo(repo_name)
            st.success("Connected to GitHub")

            col_b1, col_b2 = st.columns(2)
            if col_b1.button("🔄 Scrape Now", use_container_width=True):
                wf = repo.get_workflow("scrape_media_leads.yml")
                wf.create_dispatch("main")
                st.toast("Triggered media job scraper workflow!")
            if col_b2.button("🔍 Discover ATS", use_container_width=True):
                wf = repo.get_workflow("discover_weekly.yml")
                wf.create_dispatch("main")
                st.toast("Triggered ATS endpoint discovery!")
        except Exception as e:
            st.error(f"GitHub connection error: {e}")

@st.cache_data(ttl=300)
def load_leads(gh_token, gh_repo):
    if gh_token and gh_repo:
        g = Github(gh_token)
        repo = g.get_repo(gh_repo)
        file_content = repo.get_contents("data/media_leads.csv", ref="main")
        return pd.read_csv(io.StringIO(file_content.decoded_content.decode("utf-8")))
    return pd.read_csv("data/media_leads.csv")

try:
    df = load_leads(token, repo_name)
except Exception:
    st.info("No leads file found yet. Push the repo and trigger **Discover ATS** followed by **Scrape Now**.")
    st.stop()

if df.empty:
    st.warning("Dataset is currently empty. Run the discovery and scraper workflows first.")
    st.stop()

# KPI Summary
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Open Roles", len(df))
m2.metric("India Hub Roles (Tier 1)", len(df[df["tier"].str.contains("Tier 1", na=False)]))
m3.metric("Remote / APAC (Tier 2)", len(df[df["tier"].str.contains("Tier 2", na=False)]))
m4.metric("Hiring Companies", df["company"].nunique())

st.divider()

# Filters
f1, f2, f3, f4 = st.columns([1.2, 1.2, 1.2, 1.4])
selected_tiers = f1.multiselect("Location Tier", sorted(df["tier"].dropna().unique()), default=sorted(df["tier"].dropna().unique()))
selected_tracks = f2.multiselect("Media Track", sorted(df["track"].dropna().unique()), default=sorted(df["track"].dropna().unique()))
selected_companies = f3.multiselect("Company", sorted(df["company"].dropna().unique()))
search_query = f4.text_input("Keyword Search (Title / City)", placeholder="e.g., Producer, Mumbai, Delhi, Creative...")

filtered = df[df["tier"].isin(selected_tiers) & df["track"].isin(selected_tracks)]
if selected_companies:
    filtered = filtered[filtered["company"].isin(selected_companies)]
if search_query:
    q = search_query.lower()
    filtered = filtered[
        filtered["title"].str.lower().str.contains(q, na=False) |
        filtered["location"].str.lower().str.contains(q, na=False) |
        filtered["company"].str.lower().str.contains(q, na=False)
    ]

st.subheader(f"Matching Opportunities ({len(filtered)})")

st.dataframe(
    filtered[["company", "seniority", "title", "track", "location", "tier", "ats", "url", "scraped_at"]],
    use_container_width=True,
    hide_index=True,
    column_config={
        "url": st.column_config.LinkColumn("Apply Link", display_text="Open Role ↗"),
        "company": "Company",
        "title": "Role Title",
        "track": "Functional Track",
        "location": "Location",
        "tier": "Tier",
        "ats": "ATS",
        "scraped_at": "Last Synced"
    }
)

csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Filtered Leads (CSV)",
    data=csv_bytes,
    file_name="media_job_leads.csv",
    mime="text/csv"
)
