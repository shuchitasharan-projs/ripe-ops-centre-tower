"""
AI Project Orchestration Tower · Ripe Operations Centre Launch (fictional)
Separate board built on the same engine as the Meridian Digital board.

All data in this app is fictional. Risk scoring is a transparent, rule-based
heuristic (see calculate_risk). No machine-learning model or live AI service
is used anywhere in this app.
"""

import html

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Orchestration Tower · Ripe Ops Centre",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =============================================================================
# DESIGN TOKENS
# =============================================================================

BG = "#0A1020"
PANEL = "#111A2E"
PANEL_2 = "#16223B"
BORDER = "#22304D"
GRID = "#1C2842"
TEXT_1 = "#E6EBF5"
TEXT_2 = "#9AA8C2"
TEXT_3 = "#6B7A96"
ACCENT = "#5B8CFF"

GOOD = "#0AAC23"
WARNING = "#FBB315"
SERIOUS = "#F18A59"
CRITICAL = "#DC3C3D"
INFO = "#338CED"
NEUTRAL = "#6B7A96"

FONT = "IBM Plex Sans, Inter, -apple-system, Segoe UI, Roboto, sans-serif"
MONO = "IBM Plex Mono, SFMono-Regular, Menlo, Consolas, monospace"

STATUS_COLORS = {
    "Completed": GOOD,
    "In Progress": INFO,
    "Not Started": NEUTRAL,
    "Delayed": CRITICAL,
}
STATUS_ORDER = ["Completed", "In Progress", "Not Started", "Delayed"]
STATUS_TONE = {
    "Completed": "good",
    "In Progress": "info",
    "Not Started": "neutral",
    "Delayed": "critical",
}

RISK_COLORS = {
    "High": CRITICAL,
    "Medium": WARNING,
    "Low": INFO,
    "Closed": GOOD,
}
RISK_ORDER = ["High", "Medium", "Low", "Closed"]
RISK_SCORE = {"Closed": 0, "Low": 1, "Medium": 2, "High": 3}
RISK_TONE = {"High": "critical", "Medium": "warning", "Low": "info", "Closed": "good"}

# Priority uses neutral chips so red/amber stay reserved for risk and status.
PRIORITY_TONE = {"Critical": "neutral", "High": "neutral", "Medium": "neutral"}
HEALTH_TONE = {"At risk": "critical", "Watch": "warning", "On track": "good", "Complete": "good"}


def _stretch():
    """Full-width kwargs that work on both older and newer Streamlit releases."""
    try:
        major, minor = (int(p) for p in st.__version__.split(".")[:2])
    except ValueError:
        return {"use_container_width": True}
    if (major, minor) >= (1, 50):
        return {"width": "stretch"}
    return {"use_container_width": True}


STRETCH = _stretch()

# =============================================================================
# GLOBAL STYLES
# =============================================================================

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

.stApp {{
    background:
        radial-gradient(1100px 520px at 8% -8%, rgba(91,140,255,0.11), transparent 60%),
        radial-gradient(900px 480px at 100% 0%, rgba(51,140,237,0.06), transparent 55%),
        {BG};
    font-family: {FONT};
    color: {TEXT_1};
}}
header[data-testid="stHeader"] {{ background: transparent; }}
footer {{ visibility: hidden; }}
.block-container, [data-testid="stMainBlockContainer"] {{
    padding-top: 2.4rem;
    padding-bottom: 3rem;
    max-width: 1440px;
}}
h1, h2, h3, h4 {{ font-family: {FONT}; letter-spacing: -0.01em; }}

/* ---------- tabs as primary navigation ---------- */
[data-baseweb="tab-list"] {{
    gap: 2px;
    border-bottom: 1px solid {BORDER};
    overflow-x: auto;
    scrollbar-width: none;
}}
[data-baseweb="tab-list"]::-webkit-scrollbar {{ display: none; }}
[data-baseweb="tab"] {{
    padding: 10px 16px !important;
    color: {TEXT_2} !important;
    white-space: nowrap;
}}
[data-baseweb="tab"] p {{ font-size: 14px !important; font-weight: 500; }}
[data-baseweb="tab"][aria-selected="true"] {{ color: {TEXT_1} !important; }}
[data-baseweb="tab-highlight"] {{ background-color: {ACCENT} !important; height: 2px !important; }}
[data-baseweb="tab-border"] {{ display: none; }}

/* ---------- native widgets ---------- */
[data-testid="stExpander"] details {{
    background: {PANEL};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
[data-testid="stExpander"] summary p {{ font-size: 14px; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-color: {BORDER} !important; }}
[data-testid="stWidgetLabel"] p {{
    font-size: 11px !important;
    letter-spacing: .08em;
    text-transform: uppercase;
    color: {TEXT_2} !important;
}}
[data-testid="stSidebar"] {{ background: {PANEL}; border-right: 1px solid {BORDER}; }}
[data-testid="stDownloadButton"] button {{
    border: 1px solid {BORDER};
    background: {PANEL_2};
}}

/* ---------- header ---------- */
.tw-header {{
    display: flex; justify-content: space-between; align-items: flex-end;
    gap: 16px; flex-wrap: wrap;
    padding: 4px 0 18px 0;
}}
.tw-brand {{ display: flex; gap: 14px; align-items: center; }}
.tw-logo {{
    width: 44px; height: 44px; border-radius: 12px; flex: none;
    display: grid; place-items: center;
    background: linear-gradient(145deg, #1D2C4F, #0F1830);
    border: 1px solid #2C3D63;
    box-shadow: 0 0 0 4px rgba(91,140,255,0.06), inset 0 1px 0 rgba(255,255,255,0.06);
}}
.tw-logo span {{
    width: 16px; height: 16px; border-radius: 50%;
    border: 2px solid {ACCENT}; box-shadow: 0 0 0 4px rgba(91,140,255,0.18);
}}
.tw-eyebrow {{
    font-size: 11px; letter-spacing: .16em; text-transform: uppercase;
    color: {TEXT_2}; font-weight: 500;
}}
.tw-title {{
    font-size: 28px; font-weight: 600; color: {TEXT_1};
    line-height: 1.15; margin-top: 2px;
}}
.tw-chips {{ display: flex; gap: 8px; flex-wrap: wrap; }}
.tw-chip {{
    font-size: 12px; color: {TEXT_2};
    border: 1px solid {BORDER}; background: rgba(17,26,46,0.7);
    padding: 5px 10px; border-radius: 999px; white-space: nowrap;
}}
.tw-chip b {{ color: {TEXT_1}; font-weight: 500; }}
.tw-chip .dot {{
    display: inline-block; width: 6px; height: 6px; border-radius: 50%;
    background: {GOOD}; margin-right: 6px; vertical-align: middle;
}}

/* ---------- section headings ---------- */
.tw-section {{ margin: 22px 0 12px 0; }}
.tw-section .eyebrow {{
    font-size: 11px; letter-spacing: .14em; text-transform: uppercase; color: {ACCENT};
    font-weight: 600;
}}
.tw-section .title {{ font-size: 20px; font-weight: 600; color: {TEXT_1}; margin-top: 2px; }}
.tw-section .desc {{ font-size: 13px; color: {TEXT_2}; margin-top: 4px; max-width: 820px; }}
.tw-panel-title {{ font-size: 15px; font-weight: 600; color: {TEXT_1}; }}
.tw-panel-desc {{ font-size: 12px; color: {TEXT_2}; margin-bottom: 4px; }}

/* ---------- KPI cards ---------- */
.kpi-grid {{
    display: grid; gap: 12px;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
}}
.kpi {{
    position: relative; overflow: hidden;
    background: linear-gradient(180deg, {PANEL_2} 0%, {PANEL} 100%);
    border: 1px solid {BORDER}; border-radius: 14px;
    padding: 16px 18px 14px 18px;
}}
.kpi::before {{
    content: ""; position: absolute; left: 0; top: 0; right: 0; height: 2px;
    background: var(--kpi-accent, {BORDER});
}}
.kpi .label {{
    font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: {TEXT_2};
}}
.kpi .value {{
    font-size: 34px; font-weight: 600; color: {TEXT_1};
    font-variant-numeric: tabular-nums; line-height: 1.1; margin-top: 8px;
}}
.kpi .value small {{ font-size: 15px; color: {TEXT_3}; font-weight: 500; margin-left: 4px; }}
.kpi .sub {{ font-size: 12px; color: {TEXT_2}; margin-top: 6px; }}

/* ---------- pills ---------- */
.pill {{
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 11.5px; font-weight: 500; line-height: 1;
    padding: 5px 9px; border-radius: 999px; white-space: nowrap;
    border: 1px solid var(--pc); color: {TEXT_1};
    background: color-mix(in srgb, var(--pc) 14%, transparent);
}}
.pill i {{ width: 6px; height: 6px; border-radius: 50%; background: var(--pc); display: inline-block; }}
.pill-good {{ --pc: {GOOD}; }}
.pill-info {{ --pc: {INFO}; }}
.pill-warning {{ --pc: {WARNING}; }}
.pill-serious {{ --pc: {SERIOUS}; }}
.pill-critical {{ --pc: {CRITICAL}; }}
.pill-neutral {{ --pc: {NEUTRAL}; }}
.mono {{ font-family: {MONO}; font-size: 12px; color: {TEXT_2}; }}

/* ---------- project health cards ---------- */
.proj-grid {{
    display: grid; gap: 12px;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
}}
.proj {{
    background: {PANEL}; border: 1px solid {BORDER}; border-radius: 14px;
    padding: 16px; display: flex; flex-direction: column; gap: 10px;
    border-left: 3px solid var(--hc, {BORDER});
}}
.proj .top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
.proj .name {{ font-size: 16px; font-weight: 600; color: {TEXT_1}; }}
.bar {{ height: 6px; border-radius: 999px; background: {GRID}; overflow: hidden; }}
.bar > div {{ height: 100%; border-radius: 999px; background: {GOOD}; }}
.proj .stats {{ display: flex; justify-content: space-between; font-size: 12px; color: {TEXT_2}; }}
.proj .stats b {{ color: {TEXT_1}; font-weight: 600; font-variant-numeric: tabular-nums; }}
.proj .next {{
    font-size: 12px; color: {TEXT_2}; border-top: 1px solid {BORDER}; padding-top: 10px;
}}
.proj .next b {{ color: {TEXT_1}; font-weight: 500; }}

/* ---------- intervention cards ---------- */
.int-grid {{
    display: grid; gap: 12px;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
}}
.int {{
    background: {PANEL}; border: 1px solid {BORDER}; border-radius: 14px;
    padding: 16px 16px 14px 18px; position: relative;
    display: flex; flex-direction: column; gap: 10px;
}}
.int::before {{
    content: ""; position: absolute; left: 0; top: 14px; bottom: 14px; width: 3px;
    border-radius: 0 3px 3px 0; background: var(--sc, {BORDER});
}}
.int .top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
.int .proj-name {{ font-size: 12px; color: {TEXT_2}; }}
.int .title {{ font-size: 16px; font-weight: 600; color: {TEXT_1}; line-height: 1.3; }}
.int .meta {{ display: flex; gap: 14px; flex-wrap: wrap; font-size: 12px; color: {TEXT_2}; }}
.int .meta b {{ color: {TEXT_1}; font-weight: 500; }}
.int .k {{
    display: block; font-size: 10.5px; letter-spacing: .1em; text-transform: uppercase;
    color: {TEXT_3}; margin-bottom: 3px;
}}
.int .blocker {{ font-size: 13px; color: {TEXT_1}; }}
.int .reasons {{ display: flex; gap: 6px; flex-wrap: wrap; }}
.int .action {{
    background: rgba(91,140,255,0.08); border: 1px solid rgba(91,140,255,0.25);
    border-radius: 10px; padding: 10px 12px; font-size: 13px; color: {TEXT_1};
}}
.int .action .k {{ color: {ACCENT}; }}
.int .impact {{ font-size: 12px; color: {TEXT_2}; }}
.int .impact b {{ color: {SERIOUS}; font-weight: 600; }}

/* ---------- cascade chains ---------- */
.chain-card {{
    background: {PANEL}; border: 1px solid {BORDER}; border-radius: 14px;
    padding: 16px; margin-bottom: 12px;
}}
.chain-head {{ display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; align-items: baseline; }}
.chain-head .t {{ font-size: 15px; font-weight: 600; color: {TEXT_1}; }}
.chain-head .s {{ font-size: 12px; color: {TEXT_2}; }}
.chain {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; margin-top: 10px; }}
.node {{
    display: inline-flex; flex-direction: column; gap: 2px;
    border: 1px solid var(--nc, {BORDER}); border-radius: 10px;
    padding: 6px 10px; background: color-mix(in srgb, var(--nc) 10%, {PANEL});
    min-width: 110px;
}}
.node .id {{ font-family: {MONO}; font-size: 11.5px; color: {TEXT_1}; }}
.node .nm {{ font-size: 11.5px; color: {TEXT_2}; }}
.arrow {{ color: {TEXT_3}; font-size: 14px; }}

/* ---------- detail grid (drill-down) ---------- */
.dgrid {{
    display: grid; gap: 10px 18px;
    grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
    font-size: 13px;
}}
.dgrid .k {{
    font-size: 10.5px; letter-spacing: .1em; text-transform: uppercase; color: {TEXT_3};
}}
.dgrid .v {{ color: {TEXT_1}; margin-top: 3px; }}
.link-row {{
    display: flex; justify-content: space-between; gap: 10px; align-items: center;
    padding: 10px 0; border-bottom: 1px solid {BORDER}; font-size: 13px;
}}
.link-row:last-child {{ border-bottom: none; }}
.link-row .l {{ color: {TEXT_1}; }}
.link-row .l span {{ color: {TEXT_2}; }}

/* ---------- legend chips ---------- */
.legend {{ display: flex; gap: 14px; flex-wrap: wrap; font-size: 12px; color: {TEXT_2}; margin: 4px 0 8px 0; }}
.legend span {{ display: inline-flex; align-items: center; gap: 6px; }}
.legend i {{ width: 10px; height: 10px; border-radius: 3px; display: inline-block; }}
.legend i.ring {{ border-radius: 50%; border: 2px solid {SERIOUS}; background: transparent; }}
.legend i.line {{ width: 18px; height: 2px; border-radius: 1px; }}

/* ---------- executive brief ---------- */
.brief {{
    max-width: 920px; margin: 6px auto 0 auto;
    background: linear-gradient(180deg, #121C33 0%, {PANEL} 100%);
    border: 1px solid {BORDER}; border-radius: 18px;
    padding: 34px 40px;
}}
.brief .mast {{
    display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    border-bottom: 1px solid {BORDER}; padding-bottom: 16px;
}}
.brief .mast .org {{ font-size: 11px; letter-spacing: .16em; text-transform: uppercase; color: {TEXT_2}; }}
.brief .mast .h {{ font-size: 26px; font-weight: 600; color: {TEXT_1}; margin-top: 4px; }}
.brief .mast .d {{ font-size: 12px; color: {TEXT_2}; text-align: right; }}
.brief .headline {{
    font-size: 18px; line-height: 1.5; color: {TEXT_1}; margin: 20px 0 6px 0;
    padding-left: 14px; border-left: 3px solid {ACCENT};
}}
.brief .nums {{
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 0;
    border: 1px solid {BORDER}; border-radius: 12px; margin: 20px 0 6px 0; overflow: hidden;
}}
.brief .nums > div {{ padding: 14px 16px; border-right: 1px solid {BORDER}; }}
.brief .nums > div:last-child {{ border-right: none; }}
.brief .nums .n {{ font-size: 26px; font-weight: 600; color: {TEXT_1}; font-variant-numeric: tabular-nums; }}
.brief .nums .l {{ font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: {TEXT_2}; }}
.brief h4 {{
    font-size: 11px; letter-spacing: .16em; text-transform: uppercase; color: {ACCENT};
    margin: 26px 0 10px 0; font-weight: 600;
}}
.brief ol, .brief ul {{ margin: 0; padding-left: 20px; }}
.brief li {{ font-size: 14px; line-height: 1.55; color: {TEXT_1}; margin-bottom: 8px; }}
.brief li span.m {{ color: {TEXT_2}; }}
.brief table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
.brief th {{
    text-align: left; font-weight: 500; color: {TEXT_2}; font-size: 11px;
    letter-spacing: .08em; text-transform: uppercase;
    padding: 8px 8px 8px 0; border-bottom: 1px solid {BORDER};
}}
.brief td {{ padding: 10px 8px 10px 0; border-bottom: 1px solid {GRID}; color: {TEXT_1}; }}
.brief .foot {{
    margin-top: 26px; padding-top: 14px; border-top: 1px solid {BORDER};
    font-size: 11.5px; color: {TEXT_3};
}}
.update {{
    display: flex; gap: 12px; padding: 10px 0; border-bottom: 1px solid {GRID}; font-size: 13px;
}}
.update:last-child {{ border-bottom: none; }}

.tw-footer {{
    margin-top: 36px; padding-top: 14px; border-top: 1px solid {BORDER};
    display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    font-size: 12px; color: {TEXT_3};
}}
.empty {{
    background: {PANEL}; border: 1px dashed {BORDER}; border-radius: 14px;
    padding: 22px; text-align: center; color: {TEXT_2}; font-size: 14px;
}}

/* ---------- mobile ---------- */
@media (max-width: 640px) {{
    .block-container, [data-testid="stMainBlockContainer"] {{ padding-left: 1rem; padding-right: 1rem; padding-top: 3.2rem; }}
    .tw-title {{ font-size: 21px; }}
    .kpi .value {{ font-size: 27px; }}
    .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }}
    .int-grid, .proj-grid {{ grid-template-columns: 1fr; }}
    .brief {{ padding: 22px 18px; }}
    .brief .nums {{ grid-template-columns: repeat(2, 1fr); }}
    .brief .nums > div:nth-child(2) {{ border-right: none; }}
    .brief .nums > div:nth-child(-n+2) {{ border-bottom: 1px solid {BORDER}; }}
    .brief .mast .d {{ text-align: left; }}
    [data-baseweb="tab"] {{ padding: 10px 12px !important; }}
}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# =============================================================================
# HTML HELPERS
# =============================================================================

def esc(value):
    return html.escape(str(value))


def render_html(markup):
    """Render HTML through st.markdown without triggering Markdown code blocks."""
    flat = " ".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(flat, unsafe_allow_html=True)


def pill(text, tone):
    return f'<span class="pill pill-{tone}"><i></i>{esc(text)}</span>'


def fmt_date(ts):
    return pd.Timestamp(ts).strftime("%d %b")


def days_phrase(days):
    days = int(days)
    if days < 0:
        return f"{abs(days)}d overdue"
    if days == 0:
        return "due today"
    return f"in {days}d"


def section(eyebrow, title, desc=""):
    desc_html = f'<div class="desc">{desc}</div>' if desc else ""
    render_html(
        f'<div class="tw-section"><div class="eyebrow">{esc(eyebrow)}</div>'
        f'<div class="title">{esc(title)}</div>{desc_html}</div>'
    )


def panel_title(title, desc=""):
    desc_html = f'<div class="tw-panel-desc">{desc}</div>' if desc else ""
    render_html(f'<div class="tw-panel-title">{esc(title)}</div>{desc_html}')


def style_fig(fig, height):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=TEXT_2, size=12),
        margin=dict(l=8, r=8, t=36, b=8),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.0, x=0, xanchor="left",
            title=None, font=dict(color=TEXT_1, size=12), bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=PANEL_2, bordercolor=BORDER,
            font=dict(color=TEXT_1, family=FONT, size=12),
        ),
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=BORDER,
                     tickfont=dict(color=TEXT_2), automargin=True)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=BORDER,
                     tickfont=dict(color=TEXT_2), automargin=True)
    return fig


def show_chart(fig, key):
    st.plotly_chart(
        fig, theme=None, key=key,
        config={"displayModeBar": False, "responsive": True},
        **STRETCH,
    )


# =============================================================================
# FICTIONAL RIPE DATA — new operations centre launch
# =============================================================================

projects = pd.DataFrame([
    ["P01", "Site & Facilities Fit-out", "Critical"],
    ["P02", "IT & Network Infrastructure", "Critical"],
    ["P03", "Hiring & Onboarding", "Critical"],
    ["P04", "Training & Knowledge Transfer", "High"],
    ["P05", "Process Transition & SOPs", "High"],
    ["P06", "Security & Compliance", "Critical"],
    ["P07", "Go-Live Readiness", "Critical"]
], columns=["project_id", "project_name", "priority"])

tasks = [
    ["T101","P01","Lease signing & site handover","Arjun","Completed","2026-11-20",None,"No","None"],
    ["T102","P01","Interior fit-out & seating","Arjun","Delayed","2026-12-03","T101","Yes","Fire NOC inspection rescheduled; contractor overtime needs approval"],
    ["T103","P01","Power backup & UPS commissioning","Kavya","Not Started","2026-12-08","T102","No","Fit-out incomplete"],
    ["T201","P02","ISP links & network design","Farhan","Completed","2026-11-24",None,"No","None"],
    ["T202","P02","LAN, Wi-Fi & cabling install","Farhan","In Progress","2026-12-05","T102","No","Cabling waits on floor fit-out"],
    ["T203","P02","Workstation imaging & deployment","Divya","Not Started","2026-12-10","T202","No","Network install pending"],
    ["T204","P02","Telephony & contact-centre platform","Divya","In Progress","2026-12-02","T201","No","None"],
    ["T301","P03","Hiring plan & budget approval","Sneha","Completed","2026-11-18",None,"No","None"],
    ["T302","P03","Recruit team leads","Sneha","Completed","2026-11-26","T301","No","None"],
    ["T303","P03","Recruit 60 agents (wave 1)","Rohan","Delayed","2026-12-04","T301","No","Offer acceptance at 55% vs 80% target"],
    ["T304","P03","Background verification","Rohan","Not Started","2026-12-09","T303","No","Offers not yet accepted"],
    ["T401","P04","Training curriculum design","Tanvi","In Progress","2026-12-01",None,"No","None"],
    ["T402","P04","Train-the-trainer sessions","Tanvi","Not Started","2026-12-07","T401","No","Curriculum pending"],
    ["T403","P04","Wave 1 agent training","Imran","Not Started","2026-12-14","T304","No","Agents not yet verified"],
    ["T501","P05","Process mapping with client","Lakshmi","Completed","2026-11-25",None,"No","None"],
    ["T502","P05","SOP documentation","Lakshmi","In Progress","2026-12-04","T501","Yes","Client sign-off on escalation matrix pending"],
    ["T503","P05","Parallel run (shadow mode)","Varun","Not Started","2026-12-16","T403","No","Trained agents needed"],
    ["T601","P06","Information security policy","Nikhil","Completed","2026-11-22",None,"No","None"],
    ["T602","P06","Access control & CCTV install","Nikhil","In Progress","2026-12-06","T102","No","Fit-out incomplete"],
    ["T603","P06","ISO 27001 readiness audit","Nikhil","Not Started","2026-12-15","T602","No","Physical security controls pending"],
    ["T701","P07","Go/no-go criteria agreed","Varun","In Progress","2026-12-02",None,"Yes","Client to confirm SLA thresholds"],
    ["T702","P07","Go-live rehearsal","Varun","Not Started","2026-12-17","T503","No","Parallel run pending"],
    ["T703","P07","Operations centre go-live","Kavya","Not Started","2026-12-18","T702","No","Rehearsal pending"]
]

TASK_COLUMNS = [
    "Task ID", "Project ID", "Task", "Owner",
    "Status", "Due Date", "Dependency",
    "Decision Required", "Blocker"
]

# -----------------------------------------------------------------------------
# SIMULATED PROJECT UPDATES (fictional, scripted — not live data)
# Day 2 is the baseline. Day 3 applies a scripted set of updates
# so the rule engine can be seen re-scoring the launch programme.
# -----------------------------------------------------------------------------

SIMULATION_DAYS = {
    "Day 2 · 27 Nov 2026": {
        "review_date": "2026-11-27",
        "label": "Day 2 simulation",
        "updates": [],
    },
    "Day 3 · 28 Nov 2026": {
        "review_date": "2026-11-28",
        "label": "Day 3 simulation",
        "updates": [
            {
                "task": "T401",
                "changes": {"Status": "Completed"},
                "note": "Training curriculum signed off by the client.",
            },
            {
                "task": "T303",
                "changes": {"Blocker": "Acceptance up to 68%; referral drive launched"},
                "note": "Offer acceptance improving but still below target.",
            },
            {
                "task": "T204",
                "changes": {"Status": "Delayed", "Blocker": "Telephony vendor licence delivery slipped"},
                "note": "Contact-centre platform slipped after a vendor licence delay.",
            },
        ],
    },
}

# =============================================================================
# RISK ENGINE  (rule-based heuristic — logic unchanged from V1)
# =============================================================================

def calculate_risk(row, status_lookup):
    if row["Status"] == "Completed":
        return "Closed"

    dependency_status = status_lookup.get(row["Dependency"], None)

    if row["Status"] == "Delayed" or dependency_status == "Delayed":
        return "High"

    if row["Decision Required"] == "Yes":
        return "Medium"

    if row["Days to Due"] <= 5:
        return "Medium"

    return "Low"


def recommended_action(r):
    """V1 recommended-action rule, unchanged."""
    return (
        "Resolve blocker and confirm recovery date"
        if r["Status"] == "Delayed"
        else "Obtain pending business decision"
        if r["Decision Required"] == "Yes"
        else "Validate dependency and delivery date"
    )


def build_portfolio(sim_key):
    cfg = SIMULATION_DAYS[sim_key]

    df = pd.DataFrame(tasks, columns=TASK_COLUMNS)
    for update in cfg["updates"]:
        for field, value in update["changes"].items():
            df.loc[df["Task ID"] == update["task"], field] = value

    df["Due Date"] = pd.to_datetime(df["Due Date"])
    review_date = pd.Timestamp(cfg["review_date"])
    df["Days to Due"] = (df["Due Date"] - review_date).dt.days

    status_lookup = df.set_index("Task ID")["Status"].to_dict()
    df["Risk"] = df.apply(calculate_risk, axis=1, status_lookup=status_lookup)

    df = df.merge(
        projects,
        left_on="Project ID",
        right_on="project_id",
        how="left"
    )

    # normalise missing dependencies to None (pandas may store them as NaN)
    df["Dependency"] = pd.Series(
        [d if isinstance(d, str) and d else None for d in df["Dependency"]],
        index=df.index, dtype=object,
    )

    # ---- dependency intelligence (graph traversal over the Dependency column) ----
    parent = dict(zip(df["Task ID"], df["Dependency"]))
    children = {}
    for tid, dep in parent.items():
        if dep:
            children.setdefault(dep, []).append(tid)

    def ancestors(tid):
        chain, p = [], parent.get(tid)
        while p:
            chain.append(p)
            p = parent.get(p)
        return chain

    def descendants(tid):
        out, stack = [], list(children.get(tid, []))
        while stack:
            c = stack.pop(0)
            out.append(c)
            stack.extend(children.get(c, []))
        return out

    project_of = dict(zip(df["Task ID"], df["Project ID"]))

    df["Upstream Chain"] = df["Task ID"].map(ancestors)
    df["Downstream"] = df["Task ID"].map(descendants)
    df["Downstream Open"] = df["Downstream"].map(
        lambda ds: [d for d in ds if status_lookup[d] != "Completed"]
    )
    df["Downstream Projects"] = df["Downstream Open"].map(
        lambda ds: sorted({project_of[d] for d in ds})
    )
    df["Delayed Upstream"] = df["Upstream Chain"].map(
        lambda chain: [a for a in chain if status_lookup[a] == "Delayed"]
    )

    def cascade_type(r):
        if r["Status"] == "Completed" or not r["Delayed Upstream"]:
            return ""
        if status_lookup.get(r["Dependency"]) == "Delayed":
            return "Direct"
        return "Indirect"

    df["Cascade"] = df.apply(cascade_type, axis=1)
    df["Risk Score"] = df["Risk"].map(RISK_SCORE)

    return df, review_date, children, status_lookup


def project_summary(frame):
    rows = []
    for _, p in projects.iterrows():
        t = frame[frame["Project ID"] == p["project_id"]]
        if t.empty:
            continue
        open_t = t[t["Status"] != "Completed"]
        high = int((t["Risk"] == "High").sum())
        medium = int((t["Risk"] == "Medium").sum())
        if high:
            health = "At risk"
        elif medium:
            health = "Watch"
        elif open_t.empty:
            health = "Complete"
        else:
            health = "On track"
        nxt = open_t.sort_values("Due Date").head(1)
        rows.append({
            "project_id": p["project_id"],
            "project_name": p["project_name"],
            "priority": p["priority"],
            "total": len(t),
            "completed": int((t["Status"] == "Completed").sum()),
            "delayed": int((t["Status"] == "Delayed").sum()),
            "high": high,
            "medium": medium,
            "open": len(open_t),
            "health": health,
            "progress": (t["Status"] == "Completed").mean(),
            "next": None if nxt.empty else nxt.iloc[0],
        })
    return pd.DataFrame(rows)


# =============================================================================
# CONTROLS + HEADER
# =============================================================================

header_slot = st.container()

ctrl_view, ctrl_sim, _spacer = st.columns([2.2, 1.6, 2.2])

with ctrl_view:
    selected = st.selectbox(
        "Select workstream view",
        ["All Workstreams"] + projects["project_name"].tolist()
    )
with ctrl_sim:
    sim_key = st.selectbox(
        "Simulation day",
        list(SIMULATION_DAYS.keys()),
        help="Scripted, fictional status updates. Day 2 is the original baseline.",
    )

df, review_date, children, status_lookup = build_portfolio(sim_key)
sim_cfg = SIMULATION_DAYS[sim_key]
task_lookup = df.set_index("Task ID")

with header_slot:
    render_html(f"""
    <div class="tw-header">
      <div class="tw-brand">
        <div class="tw-logo"><span></span></div>
        <div>
          <div class="tw-eyebrow">Ripe · Operations Centre Launch</div>
          <div class="tw-title">AI Project Orchestration Tower</div>
        </div>
      </div>
      <div class="tw-chips">
        <span class="tw-chip"><span class="dot"></span>Review date <b>{review_date.strftime('%d %b %Y')}</b></span>
        <span class="tw-chip"><b>{esc(sim_cfg['label'])}</b></span>
        <span class="tw-chip">Fictional demonstration data</span>
        <span class="tw-chip">Rule-based risk engine</span>
      </div>
    </div>
    """)

if selected == "All Workstreams":
    view = df.copy()
else:
    view = df[df["project_name"] == selected].copy()

scope_label = "Full launch programme" if selected == "All Workstreams" else selected

with st.sidebar:
    st.markdown("### About this prototype")
    st.markdown(
        "All workstreams, people and dates are **fictional** (Ripe, new operations centre).\n\n"
        "**Risk scoring is rule-based, not machine learning.** For each open task:\n"
        "1. **High** — task is Delayed, or its direct dependency is Delayed\n"
        "2. **Medium** — a business decision is required\n"
        "3. **Medium** — due within 5 days of the review date\n"
        "4. **Low** — otherwise\n\n"
        "Completed tasks are **Closed**.\n\n"
        "**Cascade exposure** follows the dependency chain upstream and flags any "
        "open task with a Delayed task anywhere above it. It is shown alongside the "
        "risk score and does not change it.\n\n"
        "Simulation days apply scripted updates so you can watch the rules re-score."
    )

# =============================================================================
# NAVIGATION
# =============================================================================

tab_overview, tab_network, tab_heat, tab_projects, tab_interventions, tab_brief, tab_register = st.tabs([
    "Overview",
    "Dependency Network",
    "Risk Heatmap",
    "Project Drill-down",
    "Interventions",
    "Executive Brief",
    "Task Register",
])

# ---- shared derived values ---------------------------------------------------

total = len(view)
completed = (view["Status"] == "Completed").sum()
delayed = (view["Status"] == "Delayed").sum()
in_progress = (view["Status"] == "In Progress").sum()
high_risk = int((view["Risk"] == "High").sum())
decisions = int(((view["Decision Required"] == "Yes") & (view["Status"] != "Completed")).sum())
cascade_exposed = int((view["Cascade"] != "").sum())
open_tasks = int((view["Status"] != "Completed").sum())
summary = project_summary(view)

# V1 attention register logic, unchanged
attention = view[
    (view["Status"] == "Delayed") |
    (view["Risk"].isin(["High", "Medium"])) |
    (view["Decision Required"] == "Yes")
].copy()

if not attention.empty:
    attention["Recommended Action"] = attention.apply(recommended_action, axis=1)
    attention["_sort_decision"] = (attention["Decision Required"] == "Yes").astype(int)
    attention = attention.sort_values(
        ["Risk Score", "_sort_decision", "Days to Due"],
        ascending=[False, False, True],
    )


def reasons_for(r):
    out = []
    if r["Status"] == "Delayed":
        out.append(("Delayed", "critical"))
    if status_lookup.get(r["Dependency"]) == "Delayed":
        out.append((f"Upstream {r['Dependency']} delayed", "critical"))
    elif r["Cascade"] == "Indirect":
        out.append(("Indirect cascade", "serious"))
    if r["Decision Required"] == "Yes":
        out.append(("Decision required", "warning"))
    if r["Status"] != "Completed" and r["Days to Due"] <= 5:
        out.append((f"Due {days_phrase(r['Days to Due'])}", "warning"))
    return out


def impact_phrase(r):
    n = len(r["Downstream Open"])
    if n == 0:
        return "No downstream tasks depend on this"
    pnames = [projects.set_index("project_id").loc[p, "project_name"] for p in r["Downstream Projects"]]
    proj_word = "project" if len(pnames) == 1 else "projects"
    return f"Holds up <b>{n} open task{'s' if n != 1 else ''}</b> across {len(pnames)} {proj_word}"


def delayed_roots(frame):
    """Delayed tasks whose own upstream chain contains no delayed task."""
    return frame[(frame["Status"] == "Delayed") & (frame["Delayed Upstream"].map(len) == 0)]


def chain_paths(root):
    paths = []

    def walk(node, path):
        kids = children.get(node, [])
        if not kids:
            paths.append(path)
            return
        for k in kids:
            walk(k, path + [k])

    walk(root, [root])
    return paths


# =============================================================================
# 1 · OVERVIEW
# =============================================================================

with tab_overview:
    section(
        "Portfolio overview",
        f"{scope_label} at a glance",
        f"Status as of the {review_date.strftime('%d %b %Y')} review. "
        "Risk levels come from the rule-based engine described in the sidebar.",
    )

    pct_done = (completed / total * 100) if total else 0
    render_html(f"""
    <div class="kpi-grid">
      <div class="kpi" style="--kpi-accent:{ACCENT}">
        <div class="label">Projects</div>
        <div class="value">{view['Project ID'].nunique()}</div>
        <div class="sub">{int((summary['health'] == 'At risk').sum()) if not summary.empty else 0} at risk</div>
      </div>
      <div class="kpi" style="--kpi-accent:{INFO}">
        <div class="label">Total tasks</div>
        <div class="value">{total}</div>
        <div class="sub">{in_progress} in progress · {open_tasks} open</div>
      </div>
      <div class="kpi" style="--kpi-accent:{GOOD}">
        <div class="label">Completed</div>
        <div class="value">{completed}<small>{pct_done:.0f}%</small></div>
        <div class="sub">of all tasks in scope</div>
      </div>
      <div class="kpi" style="--kpi-accent:{CRITICAL}">
        <div class="label">Delayed</div>
        <div class="value">{delayed}</div>
        <div class="sub">tasks past their plan</div>
      </div>
      <div class="kpi" style="--kpi-accent:{CRITICAL}">
        <div class="label">High risk</div>
        <div class="value">{high_risk}</div>
        <div class="sub">delayed or blocked by a delay</div>
      </div>
      <div class="kpi" style="--kpi-accent:{WARNING}">
        <div class="label">Decisions pending</div>
        <div class="value">{decisions}</div>
        <div class="sub">business sign-offs needed</div>
      </div>
      <div class="kpi" style="--kpi-accent:{SERIOUS}">
        <div class="label">Cascade-exposed</div>
        <div class="value">{cascade_exposed}</div>
        <div class="sub">open tasks downstream of a delay</div>
      </div>
    </div>
    """)

    section("Prioritisation", "Project health", "Sorted by business priority, then health.")

    if not summary.empty:
        pr_rank = {"Critical": 0, "High": 1, "Medium": 2}
        hl_rank = {"At risk": 0, "Watch": 1, "On track": 2, "Complete": 3}
        ordered = summary.assign(
            _p=summary["priority"].map(pr_rank), _h=summary["health"].map(hl_rank)
        ).sort_values(["_p", "_h", "project_id"])

        cards = []
        for _, p in ordered.iterrows():
            tone = HEALTH_TONE[p["health"]]
            color = {"critical": CRITICAL, "warning": WARNING, "good": GOOD}[tone]
            nxt = p["next"]
            if nxt is None:
                next_html = "All tasks complete"
            else:
                next_html = (
                    f'Next: <b>{esc(nxt["Task"])}</b> · {fmt_date(nxt["Due Date"])} '
                    f'<span class="mono">({days_phrase(nxt["Days to Due"])})</span>'
                )
            cards.append(f"""
            <div class="proj" style="--hc:{color}">
              <div class="top">
                <span class="mono">{esc(p['project_id'])}</span>
                {pill(p['priority'] + ' priority', PRIORITY_TONE[p['priority']])}
              </div>
              <div class="name">{esc(p['project_name'])}</div>
              <div>{pill(p['health'], tone)}</div>
              <div class="bar"><div style="width:{p['progress'] * 100:.0f}%"></div></div>
              <div class="stats">
                <span><b>{p['completed']}/{p['total']}</b> done</span>
                <span><b>{p['delayed']}</b> delayed</span>
                <span><b>{p['high']}</b> high risk</span>
              </div>
              <div class="next">{next_html}</div>
            </div>
            """)
        render_html(f'<div class="proj-grid">{"".join(cards)}</div>')

    section("Delivery", "Delivery health and risk mix")

    left, right = st.columns([1.35, 1])

    with left:
        with st.container(border=True):
            panel_title("Project Delivery Health", "Tasks per project by status")

            delivery = view.groupby(
                ["project_name", "Status"]
            ).size().reset_index(name="Tasks")

            fig = px.bar(
                delivery,
                x="Tasks",
                y="project_name",
                color="Status",
                orientation="h",
                barmode="stack",
                category_orders={
                    "Status": STATUS_ORDER,
                    "project_name": projects["project_name"].tolist(),
                },
                color_discrete_map=STATUS_COLORS,
            )
            fig.update_traces(
                marker_line_color=PANEL, marker_line_width=2,
                hovertemplate="%{y}<br>%{fullData.name}: %{x} tasks<extra></extra>",
            )
            style_fig(fig, 360)
            fig.update_layout(
                yaxis_title="",
                xaxis_title="Number of tasks",
                legend_title="",
                barcornerradius=4,
                bargap=0.35,
            )
            fig.update_xaxes(dtick=1)
            fig.update_yaxes(showgrid=False)
            show_chart(fig, "delivery_health")

    with right:
        with st.container(border=True):
            panel_title("Delivery Risk Distribution", "All tasks in scope by risk level")

            risk = view["Risk"].value_counts().reindex(RISK_ORDER).dropna().reset_index()
            risk.columns = ["Risk", "Tasks"]

            fig2 = px.pie(
                risk,
                names="Risk",
                values="Tasks",
                hole=0.62,
                color="Risk",
                category_orders={"Risk": RISK_ORDER},
                color_discrete_map=RISK_COLORS,
            )
            fig2.update_traces(
                sort=False,
                direction="clockwise",
                marker=dict(line=dict(color=PANEL, width=3)),
                textinfo="label+value",
                textposition="outside",
                textfont=dict(color=TEXT_1, size=12),
                hovertemplate="%{label}: %{value} tasks (%{percent})<extra></extra>",
            )
            style_fig(fig2, 360)
            fig2.update_layout(
                showlegend=True,
                margin=dict(l=24, r=24, t=40, b=24),
                annotations=[dict(
                    text=f"<b style='font-size:28px;color:{TEXT_1}'>{open_tasks}</b><br>"
                         f"<span style='color:{TEXT_2}'>open tasks</span>",
                    showarrow=False, x=0.5, y=0.5, font=dict(family=FONT, size=12),
                )],
            )
            show_chart(fig2, "risk_distribution")


# =============================================================================
# 2 · DEPENDENCY NETWORK
# =============================================================================

with tab_network:
    section(
        "Dependency intelligence",
        "Dependency network and cascading impact",
        "Each lane is a project; tasks sit at their due date. Arrows run from a task to the work "
        "that depends on it. Red arrows leave a delayed task; orange arrows carry that delay further "
        "down the chain. Projects outside the current view are dimmed, not hidden, so cross-project "
        "links stay visible.",
    )

    render_html(f"""
    <div class="legend">
      <span><i style="background:{CRITICAL}"></i>High risk</span>
      <span><i style="background:{WARNING}"></i>Medium risk</span>
      <span><i style="background:{INFO}"></i>Low risk</span>
      <span><i style="background:{GOOD}"></i>Closed</span>
      <span><i class="ring"></i>Cascade-exposed</span>
      <span><i class="line" style="background:{CRITICAL}"></i>Delay origin</span>
      <span><i class="line" style="background:{SERIOUS}"></i>Delay propagation</span>
      <span><i class="line" style="background:{TEXT_3}"></i>Dependency</span>
    </div>
    """)

    with st.container(border=True):
        lane_ids = projects["project_id"].tolist()
        lane_y = {pid: len(lane_ids) - 1 - i for i, pid in enumerate(lane_ids)}
        in_view = set(view["Project ID"])

        net = df.copy()
        net["y"] = net["Project ID"].map(lane_y)
        net["x"] = net["Days to Due"]
        pos = net.set_index("Task ID")[["x", "y"]].to_dict("index")

        x_min, x_max = int(net["x"].min()) - 1, int(net["x"].max()) + 1

        nfig = go.Figure()

        # lane bands
        for pid, y in lane_y.items():
            nfig.add_shape(
                type="rect", xref="x", yref="y",
                x0=x_min - 0.5, x1=x_max + 0.5, y0=y - 0.42, y1=y + 0.42,
                fillcolor="rgba(91,140,255,0.045)" if pid in in_view else "rgba(255,255,255,0.012)",
                line=dict(width=0), layer="below",
            )

        nfig.add_vline(x=0, line=dict(color=ACCENT, width=1, dash="dot"))
        nfig.add_annotation(
            x=0, y=len(lane_ids) - 0.45, text="Review date", showarrow=False,
            font=dict(color=ACCENT, size=11), yanchor="bottom",
        )

        # edges
        for _, r in net.iterrows():
            dep = r["Dependency"]
            if not dep:
                continue
            src, dst = pos[dep], pos[r["Task ID"]]
            if status_lookup[dep] == "Delayed":
                color, width = CRITICAL, 2.2
            elif task_lookup.loc[dep, "Cascade"] and r["Status"] != "Completed":
                color, width = SERIOUS, 2.0
            else:
                color, width = TEXT_3, 1.3
            visible = r["Project ID"] in in_view or task_lookup.loc[dep, "Project ID"] in in_view
            nfig.add_annotation(
                x=dst["x"], y=dst["y"], ax=src["x"], ay=src["y"],
                xref="x", yref="y", axref="x", ayref="y",
                showarrow=True, arrowhead=2, arrowsize=1.1, arrowwidth=width,
                arrowcolor=color if visible else "rgba(107,122,150,0.25)",
                standoff=12, startstandoff=12, text="",
                opacity=1 if visible else 0.5,
            )

        # nodes — one trace per risk level so the legend and hover stay readable
        for level in RISK_ORDER:
            sub = net[net["Risk"] == level]
            if sub.empty:
                continue
            ring_color = [SERIOUS if c else PANEL for c in sub["Cascade"]]
            ring_width = [3 if c else 2 for c in sub["Cascade"]]
            opacity = [1.0 if p in in_view else 0.28 for p in sub["Project ID"]]
            nfig.add_trace(go.Scatter(
                x=sub["x"], y=sub["y"],
                mode="markers+text",
                name=f"{level} risk" if level != "Closed" else "Closed",
                text=sub["Task ID"],
                textposition="top center",
                textfont=dict(family=MONO, size=10.5, color=TEXT_1),
                marker=dict(
                    size=20, color=RISK_COLORS[level], opacity=opacity,
                    line=dict(color=ring_color, width=ring_width),
                ),
                customdata=sub[["Task", "Owner", "Status", "Blocker", "project_name"]].values,
                hovertemplate=(
                    "<b>%{text} · %{customdata[0]}</b><br>"
                    "%{customdata[4]}<br>"
                    "Owner: %{customdata[1]}<br>"
                    "Status: %{customdata[2]}<br>"
                    f"Risk: {level}<br>"
                    "Blocker: %{customdata[3]}<extra></extra>"
                ),
                showlegend=False,
            ))

        tick_days = list(range(x_min, x_max + 1, 2))
        style_fig(nfig, 520)
        nfig.update_layout(margin=dict(l=8, r=16, t=24, b=40), dragmode=False)
        nfig.update_xaxes(
            range=[x_min - 0.5, x_max + 0.5], tickvals=tick_days,
            ticktext=[(review_date + pd.Timedelta(days=d)).strftime("%d %b") for d in tick_days],
            showgrid=True, gridcolor="rgba(28,40,66,0.6)", zeroline=False, fixedrange=True,
        )
        nfig.update_yaxes(
            tickvals=list(lane_y.values()),
            ticktext=[
                f"{pid} · {name}"
                for pid, name in zip(projects["project_id"], projects["project_name"])
            ],
            range=[-0.6, len(lane_ids) - 0.2], showgrid=False, zeroline=False, fixedrange=True,
            automargin=True,
        )
        show_chart(nfig, "dependency_network")

    section(
        "Cascading risk",
        "Delay chains",
        "Each card starts at a delayed task with no delayed work above it and traces every path "
        "of work waiting on it.",
    )

    roots = delayed_roots(df)
    roots = roots[
        roots.apply(
            lambda r: r["Project ID"] in in_view
            or any(task_lookup.loc[d, "Project ID"] in in_view for d in r["Downstream"]),
            axis=1,
        )
    ]

    if roots.empty:
        render_html('<div class="empty">No delay chains in this view.</div>')
    else:
        for _, root in roots.iterrows():
            impacted = root["Downstream Open"]
            proj_names = sorted({task_lookup.loc[d, "project_name"] for d in impacted})
            rows_html = []
            for path in chain_paths(root["Task ID"]):
                nodes = []
                for tid in path:
                    t = task_lookup.loc[tid]
                    nodes.append(
                        f'<span class="node" style="--nc:{RISK_COLORS[t["Risk"]]}">'
                        f'<span class="id">{esc(tid)} · {esc(t["Risk"])}</span>'
                        f'<span class="nm">{esc(t["Task"])} · {esc(t["Owner"])}</span></span>'
                    )
                rows_html.append('<div class="chain">' + '<span class="arrow">→</span>'.join(nodes) + '</div>')
            render_html(f"""
            <div class="chain-card">
              <div class="chain-head">
                <div class="t"><span class="mono">{esc(root['Task ID'])}</span> · {esc(root['Task'])}
                  <span class="mono">({esc(root['project_name'])})</span></div>
                <div class="s">{len(impacted)} open tasks held up · {len(proj_names)} projects affected:
                  {esc(', '.join(proj_names)) if proj_names else 'none'}</div>
              </div>
              {''.join(rows_html)}
            </div>
            """)


# =============================================================================
# 3 · RISK HEATMAP
# =============================================================================

ALL_WINDOWS = ["Overdue", "0–5 days", "6–9 days", "10–14 days", "15+ days"]


def due_window(days):
    if days < 0:
        return "Overdue"
    if days <= 5:
        return "0–5 days"
    if days <= 9:
        return "6–9 days"
    if days <= 14:
        return "10–14 days"
    return "15+ days"


with tab_heat:
    section(
        "Portfolio risk",
        "Risk heatmap",
        "Open tasks by project and time to due date (the 0–5 day window matches the engine's due-soon rule). Each cell takes the colour of the highest "
        "risk level inside it and lists the tasks.",
    )

    render_html(f"""
    <div class="legend">
      <span><i style="background:{CRITICAL}"></i>High</span>
      <span><i style="background:{WARNING}"></i>Medium</span>
      <span><i style="background:{INFO}"></i>Low</span>
      <span><i style="background:{PANEL_2};border:1px solid {BORDER}"></i>No open tasks</span>
    </div>
    """)

    open_view = view[view["Status"] != "Completed"].copy()
    open_view["Window"] = open_view["Days to Due"].map(due_window)
    # show only windows that hold at least one open task anywhere in the portfolio
    used = set(df.loc[df["Status"] != "Completed", "Days to Due"].map(due_window))
    WINDOWS = [w for w in ALL_WINDOWS if w in used]

    proj_rows = [p for p in projects["project_id"] if p in set(view["Project ID"])]
    name_of = projects.set_index("project_id")["project_name"].to_dict()

    z, text, hover = [], [], []
    for pid in proj_rows:
        zr, tr, hr = [], [], []
        for w in WINDOWS:
            cell = open_view[(open_view["Project ID"] == pid) & (open_view["Window"] == w)]
            if cell.empty:
                zr.append(None)
                tr.append("")
                hr.append("No open tasks")
            else:
                zr.append(int(cell["Risk Score"].max()))
                tr.append("<br>".join(cell["Task ID"]))
                hr.append("<br>".join(
                    f"{t['Task ID']} · {t['Task']} — {t['Risk']} ({t['Status']})"
                    for _, t in cell.iterrows()
                ))
        z.append(zr)
        text.append(tr)
        hover.append(hr)

    with st.container(border=True):
        panel_title("Project × due window", "Highest risk level among open tasks in each cell")
        if not proj_rows or open_view.empty:
            render_html('<div class="empty">No open tasks in this view.</div>')
        else:
            hfig = go.Figure(go.Heatmap(
                z=z, x=WINDOWS, y=[f"{pid} · {name_of[pid]}" for pid in proj_rows],
                text=text, customdata=hover,
                texttemplate="%{text}",
                textfont=dict(family=MONO, size=11, color="#0A1020"),
                hovertemplate="<b>%{y}</b> · %{x}<br>%{customdata}<extra></extra>",
                colorscale=[
                    [0.0, INFO], [1 / 3, INFO],
                    [1 / 3, WARNING], [2 / 3, WARNING],
                    [2 / 3, CRITICAL], [1.0, CRITICAL],
                ],
                zmin=0.5, zmax=3.5, showscale=False,
                xgap=4, ygap=4, hoverongaps=False,
            ))
            style_fig(hfig, 90 + 62 * len(proj_rows))
            hfig.update_layout(
                plot_bgcolor=PANEL_2, margin=dict(l=8, r=8, t=40, b=8), dragmode=False,
            )
            hfig.update_xaxes(side="top", showgrid=False, fixedrange=True, tickfont=dict(color=TEXT_1))
            hfig.update_yaxes(autorange="reversed", showgrid=False, fixedrange=True, automargin=True)
            show_chart(hfig, "risk_heatmap")

    side_height = 80 + 34 * max(4, open_view["Owner"].nunique())
    hl, hr_ = st.columns([1, 1])

    with hl:
        with st.container(border=True):
            panel_title("Owner load", "Open tasks per owner by risk level — highlights key-person concentration")
            if open_view.empty:
                render_html('<div class="empty">No open tasks.</div>')
            else:
                owners = open_view.groupby(["Owner", "Risk"]).size().reset_index(name="Tasks")
                owner_order = (
                    open_view.groupby("Owner").size().sort_values(ascending=True).index.tolist()
                )
                ofig = px.bar(
                    owners, x="Tasks", y="Owner", color="Risk", orientation="h",
                    category_orders={"Risk": RISK_ORDER, "Owner": owner_order[::-1]},
                    color_discrete_map=RISK_COLORS,
                )
                ofig.update_traces(
                    marker_line_color=PANEL, marker_line_width=2,
                    hovertemplate="%{y}: %{x} %{fullData.name} risk<extra></extra>",
                )
                style_fig(ofig, side_height)
                ofig.update_layout(barcornerradius=4, bargap=0.35, xaxis_title="Open tasks", yaxis_title="")
                ofig.update_xaxes(dtick=1)
                ofig.update_yaxes(showgrid=False)
                show_chart(ofig, "owner_load")

    with hr_:
        with st.container(border=True):
            panel_title("Risk by business priority", "Open tasks by project priority and risk level")
            if open_view.empty:
                render_html('<div class="empty">No open tasks.</div>')
            else:
                pri = open_view.groupby(["priority", "Risk"]).size().reset_index(name="Tasks")
                pfig = px.bar(
                    pri, x="priority", y="Tasks", color="Risk",
                    category_orders={"Risk": RISK_ORDER, "priority": ["Critical", "High", "Medium"]},
                    color_discrete_map=RISK_COLORS,
                )
                pfig.update_traces(
                    marker_line_color=PANEL, marker_line_width=2,
                    hovertemplate="%{x} priority: %{y} %{fullData.name} risk<extra></extra>",
                )
                style_fig(pfig, side_height)
                pfig.update_layout(barcornerradius=4, bargap=0.45, xaxis_title="", yaxis_title="Open tasks")
                pfig.update_yaxes(dtick=1)
                pfig.update_xaxes(showgrid=False)
                show_chart(pfig, "risk_by_priority")


# =============================================================================
# 4 · PROJECT DRILL-DOWN
# =============================================================================

with tab_projects:
    section("Project drill-down", "Inspect a project", "Tasks, dependencies and cross-project links.")

    project_names = projects["project_name"].tolist()
    default_idx = project_names.index(selected) if selected in project_names else 0

    project_name = st.selectbox(
        "Choose a project to inspect",
        project_names,
        index=default_idx,
        key="drilldown"
    )

    detail = df[df["project_name"] == project_name]
    psum = project_summary(detail).iloc[0]
    tone = HEALTH_TONE[psum["health"]]
    accent = {"critical": CRITICAL, "warning": WARNING, "good": GOOD}[tone]

    render_html(f"""
    <div class="kpi-grid">
      <div class="kpi" style="--kpi-accent:{accent}">
        <div class="label">Health</div>
        <div class="value" style="font-size:24px;margin-top:12px">{pill(psum['health'], tone)}</div>
        <div class="sub">{esc(detail['project_id'].iloc[0])} · {esc(project_name)}</div>
      </div>
      <div class="kpi" style="--kpi-accent:{ACCENT}">
        <div class="label">Business priority</div>
        <div class="value" style="font-size:24px;margin-top:12px">{esc(detail['priority'].iloc[0])}</div>
        <div class="sub">set by portfolio office</div>
      </div>
      <div class="kpi" style="--kpi-accent:{GOOD}">
        <div class="label">Progress</div>
        <div class="value">{psum['progress'] * 100:.0f}<small>%</small></div>
        <div class="sub">{psum['completed']} of {psum['total']} tasks complete</div>
      </div>
      <div class="kpi" style="--kpi-accent:{CRITICAL}">
        <div class="label">High risk</div>
        <div class="value">{psum['high']}</div>
        <div class="sub">{psum['delayed']} delayed · {psum['medium']} medium</div>
      </div>
    </div>
    """)

    dl, dr = st.columns([1.6, 1])

    with dl:
        panel_title("Task path", "In due-date order. Expand a task for full detail.")
        for _, row in detail.sort_values("Due Date").iterrows():
            label = (
                f"{row['Task ID']} · {row['Task']}  —  {row['Status']} · "
                f"{row['Risk']} risk · due {fmt_date(row['Due Date'])}"
            )
            with st.expander(label):
                upstream = " → ".join(reversed(row["Upstream Chain"])) or "None"
                downstream = ", ".join(row["Downstream"]) or "None"
                cascade = row["Cascade"] or "None"
                delayed_up = ", ".join(row["Delayed Upstream"]) or "None"
                render_html(f"""
                <div class="dgrid">
                  <div><div class="k">Owner</div><div class="v">{esc(row['Owner'])}</div></div>
                  <div><div class="k">Status</div><div class="v">{pill(row['Status'], STATUS_TONE[row['Status']])}</div></div>
                  <div><div class="k">Risk</div><div class="v">{pill(row['Risk'], RISK_TONE[row['Risk']])}</div></div>
                  <div><div class="k">Due date</div><div class="v">{row['Due Date'].date()} · {days_phrase(row['Days to Due'])}</div></div>
                  <div><div class="k">Dependency</div><div class="v">{esc(row['Dependency'] or 'None')}</div></div>
                  <div><div class="k">Decision required</div><div class="v">{esc(row['Decision Required'])}</div></div>
                  <div><div class="k">Blocker</div><div class="v">{esc(row['Blocker'])}</div></div>
                  <div><div class="k">Upstream chain</div><div class="v mono">{esc(upstream)}</div></div>
                  <div><div class="k">Downstream tasks</div><div class="v mono">{esc(downstream)}</div></div>
                  <div><div class="k">Cascade exposure</div><div class="v">{esc(cascade)} <span class="mono">({esc(delayed_up)})</span></div></div>
                </div>
                """)

    with dr:
        with st.container(border=True):
            panel_title("Cross-project links", "Where this project depends on, or holds up, other teams")
            pid = detail["Project ID"].iloc[0]
            inbound, outbound = [], []
            for _, row in detail.iterrows():
                dep = row["Dependency"]
                if dep and task_lookup.loc[dep, "Project ID"] != pid:
                    src = task_lookup.loc[dep]
                    inbound.append(
                        f'<div class="link-row"><div class="l"><span class="mono">{esc(dep)}</span> '
                        f'{esc(src["Task"])}<br><span>{esc(src["project_name"])} → '
                        f'{esc(row["Task ID"])}</span></div>{pill(src["Status"], STATUS_TONE[src["Status"]])}</div>'
                    )
                for child in children.get(row["Task ID"], []):
                    c = task_lookup.loc[child]
                    if c["Project ID"] != pid:
                        outbound.append(
                            f'<div class="link-row"><div class="l"><span class="mono">{esc(child)}</span> '
                            f'{esc(c["Task"])}<br><span>{esc(c["project_name"])} ← '
                            f'{esc(row["Task ID"])}</span></div>{pill(c["Risk"], RISK_TONE[c["Risk"]])}</div>'
                        )
            render_html(
                '<div class="int"><span class="k">Depends on</span>'
                + ("".join(inbound) or '<div class="link-row"><div class="l"><span>No external dependencies</span></div></div>')
                + '</div>'
            )
            st.write("")
            render_html(
                '<div class="int"><span class="k">Holds up</span>'
                + ("".join(outbound) or '<div class="link-row"><div class="l"><span>No external dependants</span></div></div>')
                + '</div>'
            )


# =============================================================================
# 5 · INTERVENTIONS  (V1 "My Attention Today", as actionable cards)
# =============================================================================

with tab_interventions:
    st.subheader("🚨 My Attention Today")
    render_html(
        f'<div class="tw-section" style="margin-top:0"><div class="desc">'
        f'{len(attention)} tasks need attention in <b>{esc(scope_label)}</b>: delayed, rated High or '
        f'Medium risk, or waiting on a business decision. Ordered by risk, then decisions, then due date.'
        f'</div></div>'
    )

    if not attention.empty:
        cards = []
        for _, r in attention.iterrows():
            sev = RISK_COLORS[r["Risk"]]
            chips = "".join(pill(t, tone) for t, tone in reasons_for(r))
            cards.append(f"""
            <div class="int" style="--sc:{sev}">
              <div class="top">
                <span class="proj-name"><span class="mono">{esc(r['Task ID'])}</span> · {esc(r['project_name'])}</span>
                {pill(r['Risk'] + ' risk', RISK_TONE[r['Risk']])}
              </div>
              <div class="title">{esc(r['Task'])}</div>
              <div class="meta">
                <span>Owner <b>{esc(r['Owner'])}</b></span>
                <span>Due <b>{fmt_date(r['Due Date'])}</b> ({days_phrase(r['Days to Due'])})</span>
                <span>{pill(r['Status'], STATUS_TONE[r['Status']])}</span>
              </div>
              <div class="blocker"><span class="k">Blocker</span>{esc(r['Blocker'])}</div>
              <div class="reasons">{chips}</div>
              <div class="action"><span class="k">Recommended action</span>{esc(r['Recommended Action'])}</div>
              <div class="impact">{impact_phrase(r)}</div>
            </div>
            """)
        render_html(f'<div class="int-grid">{"".join(cards)}</div>')

        st.write("")
        with st.expander("Table view"):
            st.dataframe(
                attention[[
                    "project_name", "Task ID", "Task",
                    "Owner", "Status", "Risk",
                    "Due Date", "Recommended Action"
                ]].rename(columns={"project_name": "Project"}),
                hide_index=True,
                column_config={"Due Date": st.column_config.DateColumn(format="DD MMM YYYY")},
                **STRETCH,
            )
    else:
        st.success("No active attention items.")

    watch = view[(view["Cascade"] == "Indirect") & (view["Risk"] == "Low")]
    section(
        "Early warning",
        "Cascade watchlist",
        "Open tasks rated Low by the scoring rules (which only check a task's direct dependency) "
        "but with a delayed task further up their chain. Not in the register above; worth a check.",
    )
    if watch.empty:
        render_html('<div class="empty">No hidden cascade exposure in this view.</div>')
    else:
        cards = []
        for _, r in watch.sort_values("Days to Due").iterrows():
            path = " → ".join(list(reversed(r["Upstream Chain"])) + [r["Task ID"]])
            cards.append(f"""
            <div class="int" style="--sc:{SERIOUS}">
              <div class="top">
                <span class="proj-name"><span class="mono">{esc(r['Task ID'])}</span> · {esc(r['project_name'])}</span>
                {pill('Indirect cascade', 'serious')}
              </div>
              <div class="title">{esc(r['Task'])}</div>
              <div class="meta">
                <span>Owner <b>{esc(r['Owner'])}</b></span>
                <span>Due <b>{fmt_date(r['Due Date'])}</b> ({days_phrase(r['Days to Due'])})</span>
                <span>{pill(r['Risk'] + ' risk', RISK_TONE[r['Risk']])}</span>
              </div>
              <div class="blocker"><span class="k">Dependency chain</span><span class="mono">{esc(path)}</span></div>
              <div class="action"><span class="k">Suggested check</span>Confirm the delivery date with {esc(r['Owner'])} assuming the upstream delay persists</div>
            </div>
            """)
        render_html(f'<div class="int-grid">{"".join(cards)}</div>')


# =============================================================================
# 6 · EXECUTIVE BRIEF  (template-generated from the rule engine — no AI model)
# =============================================================================

with tab_brief:
    at_risk = summary[summary["health"] == "At risk"] if not summary.empty else summary
    roots_v = delayed_roots(df)
    roots_v = roots_v[
        roots_v.apply(
            lambda r: r["Project ID"] in set(view["Project ID"])
            or any(task_lookup.loc[d, "Project ID"] in set(view["Project ID"]) for d in r["Downstream"]),
            axis=1,
        )
    ] if not roots_v.empty else roots_v

    # headline
    if not roots_v.empty:
        top_root = roots_v.assign(_n=roots_v["Downstream Open"].map(len)).sort_values("_n", ascending=False).iloc[0]
        affected = sorted({task_lookup.loc[d, "project_name"] for d in top_root["Downstream Open"]}
                          | {top_root["project_name"]})
        headline = (
            f"{len(at_risk)} of {len(summary)} projects are at risk. "
            f"The biggest single exposure is {top_root['Task ID']} ({top_root['Task']}, owner "
            f"{top_root['Owner']}), which is delayed and holds up {len(top_root['Downstream Open'])} "
            f"open tasks across {len(affected)} projects."
        )
    elif high_risk:
        headline = f"{len(at_risk)} of {len(summary)} projects are at risk, with {high_risk} high-risk tasks."
    else:
        headline = f"No delays in {scope_label.lower()}. {open_tasks} tasks remain open."

    top3 = attention.head(3) if not attention.empty else attention
    decisions_df = view[(view["Decision Required"] == "Yes") & (view["Status"] != "Completed")]
    watch_next = view[
        (view["Status"] != "Completed") & (view["Days to Due"] <= 5) & (view["Risk"] != "High")
    ].sort_values("Days to Due")

    def li_task(r, extra=""):
        return (
            f"<li><b>{esc(r['Task ID'])} · {esc(r['Task'])}</b> "
            f"<span class='m'>({esc(r['project_name'])}, {esc(r['Owner'])}, due {fmt_date(r['Due Date'])})</span>"
            f"{extra}</li>"
        )

    items_top = "".join(
        li_task(r, f"<br><span class='m'>{esc(r['Recommended Action'])}. {esc(r['Blocker'])}.</span>")
        for _, r in top3.iterrows()
    ) or "<li>No interventions required.</li>"
    items_dec = "".join(
        li_task(r, f"<br><span class='m'>Blocker: {esc(r['Blocker'])}</span>")
        for _, r in decisions_df.iterrows()
    ) or "<li>No pending decisions.</li>"
    items_casc = "".join(
        f"<li><b>{esc(r['Task ID'])} · {esc(r['Task'])}</b> "
        f"<span class='m'>holds up {len(r['Downstream Open'])} open tasks: "
        f"{esc(', '.join(r['Downstream Open']))}</span></li>"
        for _, r in roots_v.iterrows()
    ) or "<li>No active delay chains.</li>"
    items_watch = "".join(
        li_task(r, f" <span class='m'>— {esc(r['Risk'])} risk, {days_phrase(r['Days to Due'])}</span>")
        for _, r in watch_next.iterrows()
    ) or "<li>Nothing else due in the next five days.</li>"

    rag_rows = "".join(
        f"<tr><td>{esc(p['project_name'])}</td><td>{esc(p['priority'])}</td>"
        f"<td>{pill(p['health'], HEALTH_TONE[p['health']])}</td>"
        f"<td>{p['completed']}/{p['total']}</td><td>{p['high']}</td></tr>"
        for _, p in summary.iterrows()
    )

    updates = sim_cfg["updates"]
    if updates:
        upd_html = "".join(
            f"<div class='update'><span class='mono'>{esc(u['task'])}</span>"
            f"<span>{esc(u['note'])} <span class='m' style='color:{TEXT_2}'>"
            f"({esc(', '.join(f'{k} → {v}' for k, v in u['changes'].items()))})</span></span></div>"
            for u in updates
        )
        updates_block = f"<h4>Since last review · simulated updates</h4>{upd_html}"
    else:
        updates_block = (
            "<h4>Since last review</h4><ul><li><span class='m'>Baseline day — no simulated updates "
            "applied. Switch to Day 3 to see the engine re-score.</span></li></ul>"
        )

    render_html(f"""
    <div class="brief">
      <div class="mast">
        <div>
          <div class="org">Ripe · Launch Programme Office</div>
          <div class="h">Daily Executive Brief</div>
        </div>
        <div class="d">{review_date.strftime('%A %d %B %Y')}<br>Scope: {esc(scope_label)}<br>{esc(sim_cfg['label'])}</div>
      </div>
      <div class="headline">{esc(headline)}</div>
      <div class="nums">
        <div><div class="n">{completed}/{total}</div><div class="l">Tasks complete</div></div>
        <div><div class="n">{delayed}</div><div class="l">Delayed</div></div>
        <div><div class="n">{high_risk}</div><div class="l">High risk</div></div>
        <div><div class="n">{decisions}</div><div class="l">Decisions pending</div></div>
      </div>
      <h4>Priority interventions</h4><ol>{items_top}</ol>
      <h4>Decisions required from leadership</h4><ul>{items_dec}</ul>
      <h4>Cascading risk</h4><ul>{items_casc}</ul>
      <h4>Watch next · due within five days</h4><ul>{items_watch}</ul>
      <h4>Project status</h4>
      <table><thead><tr><th>Project</th><th>Priority</th><th>Health</th><th>Done</th><th>High risk</th></tr></thead>
      <tbody>{rag_rows}</tbody></table>
      {updates_block}
      <div class="foot">Generated from fixed templates and the rule-based risk engine; no AI model is used.
      Fictional demonstration data.</div>
    </div>
    """)

    # plain-text export for email / Slack
    md = [
        f"# Daily Executive Brief — {review_date.strftime('%d %b %Y')}",
        f"Ripe Operations Centre · Scope: {scope_label} · {sim_cfg['label']} (fictional data)",
        "",
        headline,
        "",
        f"- Tasks complete: {completed}/{total}",
        f"- Delayed: {delayed}",
        f"- High risk: {high_risk}",
        f"- Decisions pending: {decisions}",
        "",
        "## Priority interventions",
    ]
    md += [f"{i}. {r['Task ID']} {r['Task']} ({r['project_name']}, {r['Owner']}) — {r['Recommended Action']}"
           for i, (_, r) in enumerate(top3.iterrows(), 1)] or ["None"]
    md += ["", "## Decisions required"]
    md += [f"- {r['Task ID']} {r['Task']} — {r['Blocker']}" for _, r in decisions_df.iterrows()] or ["- None"]
    md += ["", "## Cascading risk"]
    md += [f"- {r['Task ID']} holds up: {', '.join(r['Downstream Open'])}" for _, r in roots_v.iterrows()] or ["- None"]
    md += ["", "## Watch next (due within 5 days)"]
    md += [f"- {r['Task ID']} {r['Task']} — due {fmt_date(r['Due Date'])}" for _, r in watch_next.iterrows()] or ["- None"]
    md += ["", "_Generated by the rule-based engine; no AI model is used._"]

    st.write("")
    _, bc, _ = st.columns([1, 1, 1])
    with bc:
        st.download_button(
            "Download brief (.md)",
            data="\n".join(md),
            file_name=f"executive_brief_{review_date.strftime('%Y%m%d')}.md",
            mime="text/markdown",
            **STRETCH,
        )


# =============================================================================
# 7 · TASK REGISTER
# =============================================================================

with tab_register:
    st.subheader("📋 Project Task Register")

    f1, f2, f3 = st.columns(3)
    with f1:
        f_status = st.multiselect("Status", STATUS_ORDER, default=STATUS_ORDER)
    with f2:
        f_risk = st.multiselect("Risk", RISK_ORDER, default=RISK_ORDER)
    with f3:
        f_owner = st.multiselect("Owner", sorted(view["Owner"].unique()), placeholder="All owners")

    reg = view[view["Status"].isin(f_status) & view["Risk"].isin(f_risk)]
    if f_owner:
        reg = reg[reg["Owner"].isin(f_owner)]

    st.dataframe(
        reg[[
            "Project ID", "Task ID", "Task",
            "Owner", "Status", "Due Date",
            "Dependency", "Risk", "Blocker"
        ]],
        hide_index=True,
        column_config={
            "Due Date": st.column_config.DateColumn(format="DD MMM YYYY"),
            "Task": st.column_config.TextColumn(width="medium"),
            "Blocker": st.column_config.TextColumn(width="large"),
        },
        **STRETCH,
    )

    st.caption(f"{len(reg)} of {len(view)} tasks shown")
    st.download_button(
        "Download register (.csv)",
        data=reg[[
            "Project ID", "Task ID", "Task", "Owner", "Status", "Due Date",
            "Dependency", "Decision Required", "Risk", "Blocker",
        ]].to_csv(index=False),
        file_name="task_register.csv",
        mime="text/csv",
    )

# =============================================================================
# FOOTER
# =============================================================================

render_html(f"""
<div class="tw-footer">
  <span>AI Project Orchestration Tower · Ripe Ops Centre board</span>
  <span>Fictional Ripe data · {esc(sim_cfg['label'])} · Risk scores are rule-based heuristics, not machine learning</span>
</div>
""")
