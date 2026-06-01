"""
Clean Power Institute — Construction Worker Survey Dashboard
=============================================================
Run:  pip install streamlit plotly pandas   (once)
      streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter

# ────────────────────────────────────────────────────────────
# 0.  PAGE CONFIG & THEME
# ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CPI Survey Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Mono:wght@400;700&display=swap');

    /* ── Global ── */
    .stApp { background: #0B0F19; }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; color: #E2E8F0; }
    h1, h2, h3 { font-family: 'Space Mono', monospace !important; }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #0B0F19 100%);
        border-right: 1px solid #1E293B;
    }
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] span {
        color: #CBD5E1 !important;
    }

    /* ── Metric cards ── */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1E293B 0%, #111827 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px 22px;
        box-shadow: 0 4px 20px rgba(0,0,0,.35);
    }
    div[data-testid="stMetric"] label { color: #94A3B8 !important; font-size: 0.82rem; letter-spacing: .04em; }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color: #F1F5F9 !important; font-family: 'Space Mono', monospace !important; }

    /* ── Plotly charts ── */
    .stPlotlyChart { border-radius: 12px; overflow: hidden; }

    /* ── Headers ── */
    .section-header {
        font-family: 'Space Mono', monospace;
        font-size: 1.35rem;
        color: #38BDF8;
        border-bottom: 2px solid #1E293B;
        padding-bottom: 8px;
        margin-top: 2.2rem;
        margin-bottom: 1rem;
        letter-spacing: .03em;
    }
    .accent { color: #38BDF8; }
    .tag {
        display: inline-block;
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 6px;
        padding: 3px 10px;
        font-size: 0.78rem;
        color: #94A3B8;
        margin: 2px 4px 2px 0;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        background: #1E293B;
        border-radius: 8px 8px 0 0;
        border: 1px solid #334155;
        border-bottom: none;
        color: #94A3B8;
        padding: 8px 20px;
    }
    .stTabs [aria-selected="true"] {
        background: #0F172A !important;
        color: #38BDF8 !important;
        border-color: #38BDF8 !important;
    }

    /* ── Dataframe ── */
    .stDataFrame { border-radius: 12px; overflow: hidden; }

    /* ── Hide default Streamlit branding ── */
    #MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ────────────────────────────────────────────────────────────
# 1.  DATA — embedded from the 4 extracted surveys
# ────────────────────────────────────────────────────────────
RAW = [
    {
        "Survey": "CPI-000189", "Job Title": "Laborer/Installer", "Employer": "RenewableWorks",
        "Technology": "Solar", "Experience": "2-3 years", "Gender": "Female",
        "Race": "Hispanic/Latino", "Age": "18-29", "Language": "English",
        "Married": "No", "Kids": "No", "Kids Travel": "No",
        "Challenge 1": "Being on the road/away from family",
        "Challenge 2": "Hard time finding housing/campsite", "Challenge 3": None,
        "Benefit Stay 1": "Opportunities to grow in my career",
        "Benefit Stay 2": "More pay than my current job",
        "Benefit Stay 3": "Safety prioritized at company",
        "Housing": "Apartment",
        "Worried Money": "N/A", "Balance Work/Home": "Most",
        "Injured": "A few", "Mental Health": "A few", "Training Gap": "N/A",
        "Benefit Offer 1": "Access to mobile clinic at the job site",
        "Benefit Offer 2": "Discounts on items like tools or gear",
        "Benefit Offer 3": "Year-round health insurance",
        "Financial 1": "Paying down other kinds of debt",
        "Financial 2": "Paying off my truck or camper",
        "Financial 3": "Not knowing how to invest",
        "FS Short-term work": 0, "FS Workshops": 1, "FS Credit score": 0,
        "FS Trusted advisor": 1, "FS Low-interest loans": 1,
        "FS App": 0, "FS Predictable hrs": 0, "FS Discounts": 0,
        "SM WhatsApp": 1, "SM Facebook": 0, "SM TikTok": 0,
        "SM Instagram": 0, "SM Twitter/X": 0, "SM LinkedIn": 0,
        "SM Discord": 0, "SM Reddit": 0,
        "Music 1": "Country", "Music 2": "Spanish/Latin",
    },
    {
        "Survey": "CPI-000434", "Job Title": "Laborer/Installer", "Employer": None,
        "Technology": "Solar", "Experience": "4-5 years", "Gender": "Male",
        "Race": "Hispanic/Latino", "Age": "30-40", "Language": "Spanish",
        "Married": "Yes", "Kids": "No", "Kids Travel": "No",
        "Challenge 1": "Being on the road/away from family",
        "Challenge 2": None, "Challenge 3": None,
        "Benefit Stay 1": "More pay than my current job",
        "Benefit Stay 2": "A longer time period of guaranteed income",
        "Benefit Stay 3": None,
        "Housing": "Apartment",
        "Worried Money": "A few", "Balance Work/Home": "Most",
        "Injured": "A few", "Mental Health": "A few", "Training Gap": "Most",
        "Benefit Offer 1": "Certifications", "Benefit Offer 2": None, "Benefit Offer 3": None,
        "Financial 1": "Paying all of my monthly bills",
        "Financial 2": "Paying down other kinds of debt", "Financial 3": None,
        "FS Short-term work": 1, "FS Workshops": 1, "FS Credit score": 0,
        "FS Trusted advisor": 1, "FS Low-interest loans": 1,
        "FS App": 0, "FS Predictable hrs": 0, "FS Discounts": 0,
        "SM WhatsApp": 0, "SM Facebook": 1, "SM TikTok": 0,
        "SM Instagram": 0, "SM Twitter/X": 0, "SM LinkedIn": 0,
        "SM Discord": 0, "SM Reddit": 0,
        "Music 1": "Spanish/Latin", "Music 2": None,
    },
    {
        "Survey": "CPI-000438", "Job Title": "Laborer/Installer", "Employer": "RenewableWorks",
        "Technology": "Solar", "Experience": "4-5 years", "Gender": "Male",
        "Race": "Hispanic/Latino", "Age": "41-50", "Language": "Spanish",
        "Married": "No", "Kids": "Yes", "Kids Travel": "Yes",
        "Challenge 1": "Long hours and stressful deadlines",
        "Challenge 2": "Need for more safety and training",
        "Challenge 3": "Having the right tools and supplies",
        "Benefit Stay 1": "Opportunities to grow in my career",
        "Benefit Stay 2": None, "Benefit Stay 3": None,
        "Housing": "Hotel/Motel",
        "Worried Money": "A few", "Balance Work/Home": "A few",
        "Injured": "A few", "Mental Health": "None", "Training Gap": "A few",
        "Benefit Offer 1": "Certifications", "Benefit Offer 2": None, "Benefit Offer 3": None,
        "Financial 1": "Paying all of my monthly bills", "Financial 2": None, "Financial 3": None,
        "FS Short-term work": 0, "FS Workshops": 0, "FS Credit score": 0,
        "FS Trusted advisor": 0, "FS Low-interest loans": 0,
        "FS App": 0, "FS Predictable hrs": 0, "FS Discounts": 0,
        "SM WhatsApp": 1, "SM Facebook": 0, "SM TikTok": 0,
        "SM Instagram": 0, "SM Twitter/X": 0, "SM LinkedIn": 0,
        "SM Discord": 0, "SM Reddit": 0,
        "Music 1": "Spanish/Latin", "Music 2": None,
    },
    {
        "Survey": "CPI-000432", "Job Title": "Equipment Operator", "Employer": "RenewableWorks",
        "Technology": "Solar", "Experience": "6-8 years", "Gender": "Male",
        "Race": "Hispanic/Latino", "Age": "Over 50", "Language": "Spanish",
        "Married": "Yes", "Kids": "Yes", "Kids Travel": "Yes",
        "Challenge 1": "Being on the road/away from family",
        "Challenge 2": None, "Challenge 3": None,
        "Benefit Stay 1": "Paid time off", "Benefit Stay 2": None, "Benefit Stay 3": None,
        "Housing": "RV/Campground",
        "Worried Money": "About 1/2", "Balance Work/Home": "About 1/2",
        "Injured": "None", "Mental Health": "None", "Training Gap": "About 1/2",
        "Benefit Offer 1": "Low-cost training opportunities",
        "Benefit Offer 2": None, "Benefit Offer 3": None,
        "Financial 1": "Paying all of my monthly bills",
        "Financial 2": "Not having enough savings",
        "Financial 3": "Not knowing how to invest",
        "FS Short-term work": 0, "FS Workshops": 0, "FS Credit score": 0,
        "FS Trusted advisor": 0, "FS Low-interest loans": 1,
        "FS App": 0, "FS Predictable hrs": 0, "FS Discounts": 0,
        "SM WhatsApp": 1, "SM Facebook": 1, "SM TikTok": 1,
        "SM Instagram": 1, "SM Twitter/X": 1, "SM LinkedIn": 0,
        "SM Discord": 0, "SM Reddit": 0,
        "Music 1": "Spanish/Latin", "Music 2": "Hip Hop/Rap",
    },
]

df = pd.DataFrame(RAW)

# ────────────────────────────────────────────────────────────
# 2.  CHART THEMING
# ────────────────────────────────────────────────────────────
PALETTE = ["#38BDF8", "#818CF8", "#34D399", "#FBBF24", "#F87171", "#FB923C", "#A78BFA", "#2DD4BF"]
CHART_BG = "#111827"
CHART_PAPER = "#0B0F19"
GRID_COLOR = "#1E293B"

def style_fig(fig, height=380):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=CHART_PAPER,
        plot_bgcolor=CHART_BG,
        font=dict(family="DM Sans, sans-serif", color="#CBD5E1", size=13),
        margin=dict(l=20, r=20, t=50, b=20),
        height=height,
        xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        bargap=0.3,
    )
    return fig

def count_items(*cols):
    """Flatten non-null values from multiple columns into a frequency Counter."""
    items = []
    for col in cols:
        items.extend(df[col].dropna().tolist())
    return Counter(items)

# ────────────────────────────────────────────────────────────
# 3.  SIDEBAR
# ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚡ CPI Survey Dashboard")
    st.caption("Clean Power Institute\nConstruction Worker Site-Visit Surveys")
    st.divider()

    st.markdown("### Filters")
    age_opts = sorted(df["Age"].unique())
    sel_age = st.multiselect("Age Group", age_opts, default=age_opts)

    lang_opts = sorted(df["Language"].unique())
    sel_lang = st.multiselect("Primary Language", lang_opts, default=lang_opts)

    exp_opts = sorted(df["Experience"].unique(), key=lambda x: {"0":0,"2":1,"4":2,"6":3,"9":4}.get(x[0], 5))
    sel_exp = st.multiselect("Experience", exp_opts, default=exp_opts)

    mask = df["Age"].isin(sel_age) & df["Language"].isin(sel_lang) & df["Experience"].isin(sel_exp)
    fdf = df[mask]

    st.divider()
    st.metric("Filtered Responses", f"{len(fdf)}")
    st.caption(f"of {len(df)} total")

    st.divider()
    st.markdown(
        '<p style="font-size:.72rem;color:#475569;">Data source: 4 scanned surveys extracted<br>'
        'via Claude from CPI paper forms.</p>',
        unsafe_allow_html=True,
    )

# ────────────────────────────────────────────────────────────
# 4.  HEADER
# ────────────────────────────────────────────────────────────
st.markdown(
    '<h1 style="font-size:2rem;color:#F1F5F9;margin-bottom:0;">'
    '⚡ Construction Worker Survey <span class="accent">Dashboard</span></h1>',
    unsafe_allow_html=True,
)
st.caption("Clean Power Institute  ·  Site-Visit Survey Analysis  ·  Solar Projects")
st.markdown("")

# ── KPI Row ────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Responses", len(fdf))
k2.metric("Avg Experience", f"{fdf['Experience'].mode().iloc[0]}" if len(fdf) else "—")
k3.metric("Spanish-speaking", f"{(fdf['Language']=='Spanish').sum()}/{len(fdf)}")
k4.metric("Have Kids", f"{(fdf['Kids']=='Yes').sum()}/{len(fdf)}")
k5.metric("Married", f"{(fdf['Married']=='Yes').sum()}/{len(fdf)}")

st.markdown("")

# ────────────────────────────────────────────────────────────
# 5.  TABS
# ────────────────────────────────────────────────────────────
tab_overview, tab_challenges, tab_benefits, tab_finance, tab_social, tab_data = st.tabs([
    "📊 Overview", "🔧 Challenges", "🎯 Benefits & Housing",
    "💰 Financial", "📱 Social & Culture", "📋 Raw Data"
])

# ── TAB 1: OVERVIEW ────────────────────────────────────────
with tab_overview:
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-header">Demographics — Age Distribution</div>', unsafe_allow_html=True)
        age_counts = fdf["Age"].value_counts().reindex(["18-29","30-40","41-50","Over 50"], fill_value=0)
        fig = px.bar(
            x=age_counts.index, y=age_counts.values,
            color=age_counts.index,
            color_discrete_sequence=PALETTE,
            labels={"x": "", "y": "Count"},
        )
        fig.update_layout(showlegend=False, title="Age Groups")
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Demographics — Experience</div>', unsafe_allow_html=True)
        exp_order = ["0-1 years","2-3 years","4-5 years","6-8 years","9 or more years"]
        exp_counts = fdf["Experience"].value_counts().reindex(exp_order, fill_value=0)
        exp_counts = exp_counts[exp_counts.index.isin(fdf["Experience"].unique())]
        fig = px.bar(
            x=exp_counts.index, y=exp_counts.values,
            color=exp_counts.index,
            color_discrete_sequence=PALETTE[1:],
            labels={"x": "", "y": "Count"},
        )
        fig.update_layout(showlegend=False, title="Years in Construction")
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)

    c3, c4, c5 = st.columns(3)
    with c3:
        st.markdown('<div class="section-header">Gender</div>', unsafe_allow_html=True)
        gen = fdf["Gender"].value_counts()
        fig = px.pie(names=gen.index, values=gen.values, color_discrete_sequence=PALETTE, hole=0.55)
        fig.update_traces(textinfo="label+value", textfont_size=13)
        fig.update_layout(title="Gender Identity", showlegend=False)
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)

    with c4:
        st.markdown('<div class="section-header">Language</div>', unsafe_allow_html=True)
        lang = fdf["Language"].value_counts()
        fig = px.pie(names=lang.index, values=lang.values, color_discrete_sequence=PALETTE[2:], hole=0.55)
        fig.update_traces(textinfo="label+value", textfont_size=13)
        fig.update_layout(title="Primary Language", showlegend=False)
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)

    with c5:
        st.markdown('<div class="section-header">Family</div>', unsafe_allow_html=True)
        married = fdf["Married"].value_counts()
        fig = px.pie(names=married.index, values=married.values, color_discrete_sequence=[PALETTE[3], PALETTE[4]], hole=0.55)
        fig.update_traces(textinfo="label+value", textfont_size=13)
        fig.update_layout(title="Married?", showlegend=False)
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)


# ── TAB 2: CHALLENGES ──────────────────────────────────────
with tab_challenges:
    st.markdown('<div class="section-header">Top Job Challenges (Ranked)</div>', unsafe_allow_html=True)

    challenges = count_items("Challenge 1", "Challenge 2", "Challenge 3")
    ch_df = pd.DataFrame(challenges.most_common(), columns=["Challenge", "Mentions"])
    fig = px.bar(ch_df, y="Challenge", x="Mentions", orientation="h",
                 color="Mentions", color_continuous_scale=["#1E293B", "#38BDF8"],
                 text="Mentions")
    fig.update_traces(textposition="outside")
    fig.update_layout(title="All Mentioned Challenges (across ranks)", showlegend=False,
                      coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
    st.plotly_chart(style_fig(fig, 420), use_container_width=True)

    st.markdown('<div class="section-header">Co-Worker Observations (Q8)</div>', unsafe_allow_html=True)
    obs_cols = ["Worried Money", "Balance Work/Home", "Injured", "Mental Health", "Training Gap"]
    obs_labels = ["Worried about money", "Work-life balance struggles",
                  "Injured & kept working", "Mental health challenges", "Insufficient training"]
    severity_order = ["None", "A few", "About 1/2", "Most", "All", "N/A"]
    sev_colors = {"None": "#34D399", "A few": "#FBBF24", "About 1/2": "#FB923C", "Most": "#F87171", "All": "#EF4444", "N/A": "#475569"}

    obs_data = []
    for col, label in zip(obs_cols, obs_labels):
        vc = fdf[col].value_counts()
        for sev in severity_order:
            obs_data.append({"Observation": label, "Severity": sev, "Count": vc.get(sev, 0)})
    obs_df = pd.DataFrame(obs_data)
    obs_df = obs_df[obs_df["Count"] > 0]

    fig = px.bar(obs_df, x="Count", y="Observation", color="Severity", orientation="h",
                 color_discrete_map=sev_colors, barmode="stack",
                 category_orders={"Severity": severity_order})
    fig.update_layout(title="How many co-workers experience these issues?", yaxis=dict(autorange="reversed"))
    st.plotly_chart(style_fig(fig, 400), use_container_width=True)


# ── TAB 3: BENEFITS & HOUSING ──────────────────────────────
with tab_benefits:
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-header">Benefits to Stay (Q6)</div>', unsafe_allow_html=True)
        stay = count_items("Benefit Stay 1", "Benefit Stay 2", "Benefit Stay 3")
        stay_df = pd.DataFrame(stay.most_common(), columns=["Benefit", "Mentions"])
        # Shorten labels for display
        stay_df["Short"] = stay_df["Benefit"].str[:40] + stay_df["Benefit"].apply(lambda x: "…" if len(x) > 40 else "")
        fig = px.bar(stay_df, y="Short", x="Mentions", orientation="h",
                     color="Mentions", color_continuous_scale=["#1E293B", "#818CF8"], text="Mentions")
        fig.update_traces(textposition="outside")
        fig.update_layout(title="What makes workers stay?", showlegend=False,
                          coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
        st.plotly_chart(style_fig(fig, 380), use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Benefits to Offer (Q9)</div>', unsafe_allow_html=True)
        offer = count_items("Benefit Offer 1", "Benefit Offer 2", "Benefit Offer 3")
        off_df = pd.DataFrame(offer.most_common(), columns=["Benefit", "Mentions"])
        fig = px.bar(off_df, y="Benefit", x="Mentions", orientation="h",
                     color="Mentions", color_continuous_scale=["#1E293B", "#34D399"], text="Mentions")
        fig.update_traces(textposition="outside")
        fig.update_layout(title="What benefits should CPI create?", showlegend=False,
                          coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
        st.plotly_chart(style_fig(fig, 380), use_container_width=True)

    st.markdown('<div class="section-header">Housing Preferences (Q7)</div>', unsafe_allow_html=True)
    housing = fdf["Housing"].value_counts()
    fig = px.pie(names=housing.index, values=housing.values, color_discrete_sequence=PALETTE, hole=0.5)
    fig.update_traces(textinfo="label+value+percent", textfont_size=13)
    fig.update_layout(title="Top Housing Choice")
    st.plotly_chart(style_fig(fig, 350), use_container_width=True)


# ── TAB 4: FINANCIAL ───────────────────────────────────────
with tab_finance:
    st.markdown('<div class="section-header">Top Financial Concerns (Q10)</div>', unsafe_allow_html=True)
    fin = count_items("Financial 1", "Financial 2", "Financial 3")
    fin_df = pd.DataFrame(fin.most_common(), columns=["Concern", "Mentions"])
    fin_df["Short"] = fin_df["Concern"].str[:45] + fin_df["Concern"].apply(lambda x: "…" if len(x) > 45 else "")
    fig = px.bar(fin_df, y="Short", x="Mentions", orientation="h",
                 color="Mentions", color_continuous_scale=["#1E293B", "#FBBF24"], text="Mentions")
    fig.update_traces(textposition="outside")
    fig.update_layout(title="What keeps workers up at night financially?",
                      showlegend=False, coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
    st.plotly_chart(style_fig(fig, 380), use_container_width=True)

    st.markdown('<div class="section-header">Financial Stress Relief Preferences (Q11)</div>', unsafe_allow_html=True)
    fs_cols = {
        "FS Short-term work": "Short-term work in another trade",
        "FS Workshops": "Workshops on managing finances",
        "FS Credit score": "Ways to build credit score",
        "FS Trusted advisor": "Someone I trust to talk with",
        "FS Low-interest loans": "Low-interest, short-term loans",
        "FS App": "App to track finances",
        "FS Predictable hrs": "More consistent/predictable hours",
        "FS Discounts": "Discounts on common items",
    }
    fs_data = []
    for col, label in fs_cols.items():
        fs_data.append({"Support Type": label, "Workers": int(fdf[col].sum())})
    fs_df = pd.DataFrame(fs_data).sort_values("Workers", ascending=True)

    fig = px.bar(fs_df, y="Support Type", x="Workers", orientation="h",
                 color="Workers", color_continuous_scale=["#1E293B", "#F87171"], text="Workers")
    fig.update_traces(textposition="outside")
    fig.update_layout(title="Which supports would help most? (check all that apply)",
                      showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(style_fig(fig, 420), use_container_width=True)


# ── TAB 5: SOCIAL & CULTURE ────────────────────────────────
with tab_social:
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-header">Social Media Platforms Used (Q12)</div>', unsafe_allow_html=True)
        sm_cols = {
            "SM WhatsApp": "WhatsApp", "SM Facebook": "Facebook", "SM TikTok": "TikTok",
            "SM Instagram": "Instagram", "SM Twitter/X": "Twitter/X", "SM LinkedIn": "LinkedIn",
            "SM Discord": "Discord", "SM Reddit": "Reddit",
        }
        sm_data = [{"Platform": label, "Users": int(fdf[col].sum())} for col, label in sm_cols.items()]
        sm_df = pd.DataFrame(sm_data).sort_values("Users", ascending=True)

        fig = px.bar(sm_df, y="Platform", x="Users", orientation="h",
                     color="Users", color_continuous_scale=["#1E293B", "#38BDF8"], text="Users")
        fig.update_traces(textposition="outside")
        fig.update_layout(title="Weekly social media usage", showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(style_fig(fig, 400), use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Music Preferences (Q14)</div>', unsafe_allow_html=True)
        music = count_items("Music 1", "Music 2")
        mus_df = pd.DataFrame(music.most_common(), columns=["Genre", "Mentions"])
        fig = px.bar(mus_df, x="Genre", y="Mentions",
                     color="Genre", color_discrete_sequence=PALETTE[2:], text="Mentions")
        fig.update_traces(textposition="outside")
        fig.update_layout(title="Favorite music genres", showlegend=False)
        st.plotly_chart(style_fig(fig, 400), use_container_width=True)


# ── TAB 6: RAW DATA ────────────────────────────────────────
with tab_data:
    st.markdown('<div class="section-header">Full Survey Response Table</div>', unsafe_allow_html=True)
    display_cols = [
        "Survey", "Job Title", "Experience", "Age", "Gender", "Race", "Language",
        "Married", "Kids", "Housing", "Challenge 1", "Challenge 2",
        "Financial 1", "Benefit Offer 1",
    ]
    st.dataframe(fdf[display_cols], use_container_width=True, height=250)

    st.markdown('<div class="section-header">Export</div>', unsafe_allow_html=True)
    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️  Download Filtered Data as CSV", csv, "cpi_survey_data.csv", "text/csv")

# ────────────────────────────────────────────────────────────
# FOOTER
# ────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<p style="text-align:center;color:#475569;font-size:.75rem;">'
    '⚡ Clean Power Institute  ·  Survey Dashboard  ·  Built with Streamlit + Plotly</p>',
    unsafe_allow_html=True,
)
