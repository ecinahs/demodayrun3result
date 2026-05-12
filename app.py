"""
DataUp Demo Day — Interactive Judging Dashboard
"""
import math
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="DataUp Demo Day — Judging Results",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Colour scheme (light) ─────────────────────────────────────────────────────
BG     = "#f5f7fa"
PANEL  = "#ffffff"
TEXT   = "#1e293b"
BORDER = "#e2e8f0"
DIM    = "#64748b"

TEAM_PALETTE = ["#3b82f6", "#ef4444", "#f59e0b", "#8b5cf6", "#10b981", "#f97316"]

AWARD_COLORS = {
    "Best Data Storytelling":      "#3b82f6",
    "Most Creative Visualisation": "#f59e0b",
    "Best MDDI Impact":            "#ef4444",
    "Best Theme Application":      "#8b5cf6",
}
AWARD_ICONS = {
    "Best Data Storytelling":      "📖",
    "Most Creative Visualisation": "🎨",
    "Best MDDI Impact":            "💡",
    "Best Theme Application":      "🎯",
}

PLOTLY_BASE = dict(
    paper_bgcolor=BG,
    plot_bgcolor=PANEL,
    font_color=TEXT,
    font_family="Inter, Arial, sans-serif",
    legend=dict(bgcolor=PANEL, bordercolor=BORDER, borderwidth=1),
    margin=dict(t=50, b=40, l=40, r=20),
)

st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
  .stApp {{ background-color:{BG}; color:{TEXT}; font-family:'Inter',sans-serif; }}
  section[data-testid="stSidebar"] {{
      background-color:{PANEL}; border-right:1px solid {BORDER};
  }}
  h1, h2, h3, h4 {{ color:{TEXT} !important; font-family:'Inter',sans-serif; }}
  .stMarkdown hr {{ border-color:{BORDER}; }}
  div[data-testid="stDataFrameResizable"] {{ border:1px solid {BORDER}; border-radius:8px; }}
  .winner-card {{
      background:{PANEL}; border-radius:12px; padding:20px 16px;
      border-top:4px solid;
      border-left:1px solid {BORDER}; border-right:1px solid {BORDER}; border-bottom:1px solid {BORDER};
      text-align:center; height:100%;
      box-shadow:0 1px 4px rgba(0,0,0,0.06);
  }}
  .award-lbl {{
      font-size:11px; color:{DIM}; margin-bottom:6px;
      letter-spacing:.06em; text-transform:uppercase; font-weight:600;
  }}
  .team-nm  {{ font-size:16px; font-weight:700; margin:6px 0 4px; line-height:1.3; color:{TEXT}; }}
  .team-sc  {{ font-size:32px; font-weight:800; }}
  .team-sc small {{ font-size:13px; font-weight:400; color:{DIM}; }}
  .team-mb  {{ font-size:11px; color:{DIM}; margin-top:6px; }}
</style>
""", unsafe_allow_html=True)


# ── Data definitions ──────────────────────────────────────────────────────────
CSV_PATH = "data/judging_results.csv"

AWARDS = {
    "Best Data Storytelling": [
        "Criteria 1: Clarity of Insights",
        "Criteria 2: Logical Flow",
        "Criteria 3: Minimal Cognitive Load",
        "Criteria 4: Audience Alignment",
        "Criteria 5: Effective Use of Text",
    ],
    "Most Creative Visualisation": [
        "Criteria 1: Visual Appeal",
        "Criteria 2: Creativity in Charts/Layouts",
        "Criteria 3: Use of Color & Space",
        "Criteria 4: Consistency & Aesthetics",
        "Criteria 5: Interactivity",
    ],
    "Best MDDI Impact": [
        "Criteria 1: Actionable Insights",
        "Criteria 2: Relevance to MDDI/Division",
        "Criteria 3: Feasibility of Impact",
        "Criteria 4: Scalability and Broader Impact",
        "Criteria 5: Data-Based Decision Making",
    ],
    "Best Theme Application": [
        "Criteria 1: Relevance to Theme",
        "Criteria 2: Consistency of Theme Integration –",
        "Criteria 3: Interpretation of Theme",
    ],
}
ALL_CRITERIA = [c for cols in AWARDS.values() for c in cols]

TEAM_ORDER = [
    "Power AI",
    "Razor-sharp Dashboard Detectives",
    "Rigorous Data Dashboarders",
    "Tech Tag!",
    "BBT (Beyond Basic Trends)",
    "Digital Realist",
]
TEAM_META = {
    "Power AI":                         ("Mavis Chung & Lu Caixia",           "Are AI talent and jobs in Singapore power enough to keep us ahead?"),
    "Razor-sharp Dashboard Detectives": ("Heng Yiyu & Kuek Jieyin",           "The enterprise AI Readiness Landscape"),
    "Rigorous Data Dashboarders":       ("Eugene Teng & Jethro Tan",           "AI Course Uptake & Value Dashboard"),
    "Tech Tag!":                        ("Nur Syahidah & Tan Su-Yin",          "Tech (job-trends) — Tag (over to you)"),
    "BBT (Beyond Basic Trends)":        ("Seok Hieng, Hsiang Ti & Kenneth Ho", "Decoding AI Usage in Singapore"),
    "Digital Realist":                  ("Daphne Ong & Rose Baey",            "How might Info Group Officers best uplift their AI abilities?"),
}


def hex_rgba(h: str, a: float) -> str:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{a})"


def fmt_cell(v) -> str:
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    return f"{v:.2f}"


@st.cache_data
def load_raw() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH, skiprows=5)

    def short_name(full: str) -> str:
        s = str(full).strip()
        if len(s) > 2 and s[1:3] == ") ":
            s = s[3:]
        for sep in [" by ", " ["]:
            if sep in s:
                s = s.split(sep)[0]
        return s.strip()

    df["Team"] = df["Dashboard"].apply(short_name)
    return df


raw = load_raw()


# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("Filters")
all_judges = sorted(raw["Name of Judge"].unique())
sel_judges = st.sidebar.multiselect("Judge(s)", all_judges, default=all_judges)
if not sel_judges:
    sel_judges = all_judges

df = raw[raw["Name of Judge"].isin(sel_judges)].copy()
n_judges = len(sel_judges)

st.sidebar.markdown("---")
st.sidebar.caption(f"{n_judges} / {len(all_judges)} judges selected")
for j in all_judges:
    st.sidebar.caption(("✓ " if j in sel_judges else "○ ") + j)


# ── Compute scores ────────────────────────────────────────────────────────────
for award, cols in AWARDS.items():
    df[f"_cat_{award}"] = df[cols].mean(axis=1)

df["_overall"] = df[ALL_CRITERIA].mean(axis=1)

cat_scores  = {a: df.groupby("Team")[f"_cat_{a}"].mean() for a in AWARDS}
overall_avg = df.groupby("Team")["_overall"].mean().reindex(TEAM_ORDER)


# ── Header ────────────────────────────────────────────────────────────────────
st.title("DataUp Demo Day — Judging Results")
st.caption(
    f"14 May 2026  ·  6 teams  ·  9 judges  ·  "
    f"18 criteria across 4 award categories  ·  "
    f"**{n_judges} judge(s) selected**"
)
st.markdown("---")


# ── Award winner cards ────────────────────────────────────────────────────────
st.subheader("Award Winners")
card_cols = st.columns(4)
for col, (award, scores) in zip(card_cols, cat_scores.items()):
    winner  = scores.idxmax()
    score   = scores.max()
    color   = AWARD_COLORS[award]
    icon    = AWARD_ICONS[award]
    members = TEAM_META.get(winner, ("", ""))[0]
    with col:
        st.markdown(f"""
        <div class="winner-card" style="border-top-color:{color}">
            <div class="award-lbl">{icon}&nbsp; {award}</div>
            <div class="team-nm">{winner}</div>
            <div class="team-sc" style="color:{color}">{score:.2f}
                <small>/ 5.00</small>
            </div>
            <div class="team-mb">{members}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")


# ── Row 1: Leaderboard + Radar ────────────────────────────────────────────────
col_l, col_r = st.columns(2)

with col_l:
    st.subheader("Overall Leaderboard")
    ov = overall_avg.sort_values(ascending=True).reset_index()
    ov.columns = ["Team", "Score"]
    colors_bar = [TEAM_PALETTE[TEAM_ORDER.index(t)] for t in ov["Team"]]

    fig = go.Figure(go.Bar(
        x=ov["Score"], y=ov["Team"], orientation="h",
        marker_color=colors_bar,
        text=[f"{v:.2f}" for v in ov["Score"]],
        textposition="outside",
        textfont=dict(color=TEXT),
    ))
    fig.update_layout(
        title="Average across all 18 criteria",
        xaxis=dict(range=[0, 5.6], gridcolor=BORDER, title="Score (out of 5)",
                   linecolor=BORDER, zerolinecolor=BORDER),
        yaxis=dict(gridcolor=BORDER, linecolor=BORDER),
        height=340,
        **PLOTLY_BASE,
    )
    st.plotly_chart(fig, use_container_width=True)

with col_r:
    st.subheader("Radar — Category Averages")
    short_lbls = ["Storytelling", "Visualisation", "MDDI Impact", "Theme"]

    fig = go.Figure()
    for i, team in enumerate(TEAM_ORDER):
        vals = [cat_scores[a].get(team, 0) for a in AWARDS]
        fig.add_trace(go.Scatterpolar(
            r=vals + [vals[0]],
            theta=short_lbls + [short_lbls[0]],
            name=team,
            line=dict(color=TEAM_PALETTE[i], width=2),
            fill="toself",
            fillcolor=hex_rgba(TEAM_PALETTE[i], 0.10),
        ))
    fig.update_layout(
        polar=dict(
            bgcolor=PANEL,
            radialaxis=dict(visible=True, range=[0, 5], gridcolor=BORDER,
                            color=DIM, tickfont=dict(color=DIM)),
            angularaxis=dict(gridcolor=BORDER, color=TEXT),
        ),
        height=340,
        showlegend=True,
        **PLOTLY_BASE,
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")


# ── Row 2: Category grouped bar ───────────────────────────────────────────────
st.subheader("Category Score Breakdown by Team")

short_cat_names = {
    "Best Data Storytelling":      "Storytelling",
    "Most Creative Visualisation": "Visualisation",
    "Best MDDI Impact":            "MDDI Impact",
    "Best Theme Application":      "Theme",
}

fig = go.Figure()
for i, team in enumerate(TEAM_ORDER):
    x_labels = [short_cat_names[a] for a in AWARDS]
    y_vals   = [round(cat_scores[a].get(team, 0), 2) for a in AWARDS]
    fig.add_trace(go.Bar(
        name=team, x=x_labels, y=y_vals,
        marker_color=TEAM_PALETTE[i],
        text=[f"{v:.2f}" for v in y_vals],
        textposition="outside",
        textfont=dict(color=TEXT),
    ))

fig.update_layout(
    barmode="group",
    xaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
    yaxis=dict(range=[0, 5.8], gridcolor=BORDER, linecolor=BORDER,
               zerolinecolor=BORDER, title="Average Score"),
    height=400,
    **PLOTLY_BASE,
)
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")


# ── Row 3: Judge × Team heatmap ───────────────────────────────────────────────
st.subheader("Judge Scores Heatmap")

pivot = (
    df.groupby(["Name of Judge", "Team"])["_overall"]
    .mean()
    .unstack()
    .reindex(columns=TEAM_ORDER)
)
z_vals = pivot.values.tolist()
z_text = [[fmt_cell(v) for v in row] for row in z_vals]

fig = go.Figure(go.Heatmap(
    z=z_vals,
    x=pivot.columns.tolist(),
    y=pivot.index.tolist(),
    colorscale=[[0, "#eff6ff"], [0.5, "#93c5fd"], [1, "#1d4ed8"]],
    zmin=1, zmax=5,
    text=z_text,
    texttemplate="%{text}",
    textfont=dict(color=TEXT, size=12),
    hoverongaps=False,
    colorbar=dict(
        title=dict(text="Avg Score", font=dict(color=TEXT)),
        tickfont=dict(color=TEXT),
        outlinecolor=BORDER,
        outlinewidth=1,
    ),
))
fig.update_layout(
    title="Average Overall Score — Judge × Team",
    xaxis=dict(side="bottom", linecolor=BORDER, tickangle=-20),
    yaxis=dict(linecolor=BORDER),
    height=max(280, 60 * n_judges + 80),
    **PLOTLY_BASE,
)
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")


# ── Team deep dive ────────────────────────────────────────────────────────────
st.subheader("Team Deep Dive")
sel_team = st.selectbox("Select a team", TEAM_ORDER)

members, topic = TEAM_META.get(sel_team, ("", ""))
st.caption(f"**{members}** — _{topic}_")

team_rows = df[df["Team"] == sel_team]
crit_avg  = team_rows[ALL_CRITERIA].mean()
crit_lbls = [c.split(": ", 1)[-1] for c in ALL_CRITERIA]

crit_colors = []
for award, cols in AWARDS.items():
    crit_colors.extend([AWARD_COLORS[award]] * len(cols))

fig = go.Figure(go.Bar(
    x=crit_avg.values,
    y=crit_lbls,
    orientation="h",
    marker_color=crit_colors,
    text=[f"{v:.2f}" for v in crit_avg.values],
    textposition="outside",
    textfont=dict(color=TEXT),
))
fig.add_vline(
    x=float(crit_avg.mean()), line_dash="dot", line_color=DIM,
    annotation_text=f"Team avg: {crit_avg.mean():.2f}",
    annotation_font_color=DIM, annotation_position="top right",
)
fig.update_layout(
    title=f"Criteria Scores — {sel_team}",
    xaxis=dict(range=[0, 5.6], gridcolor=BORDER, linecolor=BORDER,
               zerolinecolor=BORDER, title="Score (out of 5)"),
    yaxis=dict(gridcolor=BORDER, linecolor=BORDER, autorange="reversed"),
    height=560,
    **PLOTLY_BASE,
)
st.plotly_chart(fig, use_container_width=True)

leg_cols = st.columns(4)
for lcol, (award, color) in zip(leg_cols, AWARD_COLORS.items()):
    lcol.markdown(
        f"<span style='display:inline-block;width:12px;height:12px;"
        f"background:{color};border-radius:2px;margin-right:6px'></span>"
        f"<small style='color:{DIM}'>{award}</small>",
        unsafe_allow_html=True,
    )

st.markdown(f"**Per-judge raw scores — {sel_team}**")
rename_map = {c: c.split(": ", 1)[-1] for c in ALL_CRITERIA}
judge_tbl  = team_rows.set_index("Name of Judge")[ALL_CRITERIA].rename(columns=rename_map)
avg_row    = judge_tbl.mean().round(2).to_frame("AVG").T
judge_tbl  = pd.concat([judge_tbl, avg_row]).round(2)
st.dataframe(
    judge_tbl.style.background_gradient(cmap="Blues", vmin=1, vmax=5),
    use_container_width=True,
)

st.markdown("---")


# ── Raw data expander ─────────────────────────────────────────────────────────
with st.expander("Raw Judging Data"):
    display_cols = ["Name of Judge", "Team"] + ALL_CRITERIA
    st.dataframe(
        df[display_cols].reset_index(drop=True),
        use_container_width=True, height=300,
    )
    st.caption(f"{len(df)} responses from {n_judges} judge(s).")
