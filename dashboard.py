import io
import pandas as pd
import streamlit as st
from github import Github

st.set_page_config(page_title="Media & Content Lead Engine", page_icon="🎬", layout="wide")

st.title("🎬 Media, OTT & Creative Lead Engine")
st.caption("Automated multi-ATS tracker for Production, Editorial, Branded Content, PR & Creative roles across India & APAC.")

# GitHub Configuration & Controls
with st.sidebar:
    st.header("⚙️ GitHub Sync & Controls")
    token = st.secrets.get("GITHUB_TOKEN", "") or st.text_input("GitHub PAT", type="password")
    repo_name = st.secrets.get("GITHUB_REPO", "") or st.text_input(
        "Repo (owner/repo)", placeholder="karantyagi/media-jobs-lead-engine"
    )

    if token and repo_name:
        try:
            g = Github(token)
            repo = g.get_repo(repo_name)
            st.success("Connected to GitHub")

            col_b1, col_b2 = st.columns(2)
            if col_b1.button("🔄 Scrape Now", use_container_width=True):
                wf = repo.get_workflow("scrape_media_leads.yml")
                wf.create_dispatch("main")
                st.toast("Triggered media job scraper! Wait ~30s, then click Reload CSV.")
            if col_b2.button("🔍 Discover ATS", use_container_width=True):
                wf = repo.get_workflow("discover_weekly.yml")
                wf.create_dispatch("main")
                st.toast("Triggered ATS endpoint discovery!")

            if st.button("📥 Reload CSV Cache", use_container_width=True):
                st.cache_data.clear()
                st.rerun()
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

# Ensure schema compatibility even if CSV predates newer scraper columns
if "seniority" not in df.columns:
    df["seniority"] = "Unspecified"

# KPI Summary
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Open Roles", len(df))
m2.metric("India Hub Roles (Tier 1)", len(df[df["tier"].str.contains("Tier 1", na=False)]))
m3.metric("Remote / APAC (Tier 2)", len(df[df["tier"].str.contains("Tier 2", na=False)]))
m4.metric("Hiring Companies", df["company"].nunique())

st.divider()

# Filters
f1, f2, f3, f4, f5 = st.columns([1.1, 1.2, 1.1, 1.1, 1.3])
tier_options = sorted(df["tier"].dropna().unique())
track_options = sorted(df["track"].dropna().unique())
seniority_options = sorted(df["seniority"].dropna().unique())
company_options = sorted(df["company"].dropna().unique())

selected_tiers = f1.multiselect("Location Tier", tier_options, default=tier_options)
selected_tracks = f2.multiselect("Media Track", track_options, default=track_options)
selected_seniority = f3.multiselect("Seniority", seniority_options, default=seniority_options)
selected_companies = f4.multiselect("Company", company_options)
search_query = f5.text_input("Keyword Search", placeholder="Producer, Mumbai, Delhi...")

filtered = df[
    df["tier"].isin(selected_tiers)
    & df["track"].isin(selected_tracks)
    & df["seniority"].isin(selected_seniority)
]

if selected_companies:
    filtered = filtered[filtered["company"].isin(selected_companies)]

if search_query:
    q = search_query.lower()
    filtered = filtered[
        filtered["title"].str.lower().str.contains(q, na=False)
        | filtered["location"].str.lower().str.contains(q, na=False)
        | filtered["company"].str.lower().str.contains(q, na=False)
    ]

st.subheader(f"Matching Opportunities ({len(filtered)})")

desired_cols = ["company", "title", "track", "seniority", "location", "tier", "ats", "url", "scraped_at"]
display_cols = [c for c in desired_cols if c in filtered.columns]

st.dataframe(
    filtered[display_cols],
    use_container_width=True,
    hide_index=True,
    column_config={
        "url": st.column_config.LinkColumn("Apply Link", display_text="Open Role ↗"),
        "company": "Company",
        "title": "Role Title",
        "track": "Functional Track",
        "seniority": "Seniority",
        "location": "Location",
        "tier": "Tier",
        "ats": "ATS",
        "scraped_at": "Last Synced",
    },
)

csv_bytes = filtered[display_cols].to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Filtered Leads (CSV)",
    data=csv_bytes,
    file_name="media_job_leads.csv",
    mime="text/csv",
)
