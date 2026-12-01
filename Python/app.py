"""
HEALTH CARE - Interactive Healthcare Analytics Dashboard
=======================================================
Python + Streamlit + Pandas + Plotly (Express & Graph Objects).

Pages
-----
1. Cover page            - project title, doctor, team, "Start Dashboard" button
2. Patient Overview      - patient KPIs, demographics, admissions and trend charts
3. Medical & Financial   - billing, medication, test-result and hospital analytics

How the interactivity works
---------------------------
* ONE filter state (st.session_state["flt"]) is shared by the sidebar widgets
  and by clicks / box-selections on the charts, so they are never out of sync.
* Every chart is cross-filtered by all *other* active filters. A chart does
  NOT apply the filter of its own dimension, so all its categories stay visible
  and the selected ones are highlighted (teal) while the rest are faded.
* KPIs use every active filter.
* The filter state lives in session_state under non-widget keys, so selections
  survive page navigation.
"""
from __future__ import annotations

import hashlib
import html
import re
from functools import partial
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =============================================================================
# 1. CONSTANTS & THEME
# =============================================================================
DATA_PATH = Path(__file__).parent / "data" / "healthcare_enhanced_after_v2.csv"

NAVY, BLUE, TEAL = "#12304A", "#2196C9", "#20B8A5"
LIGHT_BLUE, WHITE, LIGHT_GRAY = "#EAF5FA", "#FFFFFF", "#F4F7FA"
FADED = "#C7DCE9"          # colour of non-selected bars while something is selected
FONT = "Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

CHART_H = 350              # px per chart  -> two chart rows fit a 1920x1080 screen
TOP_N_HOSPITALS = 300      # hospital filter lists the N busiest hospitals

PROJECT_TITLE = "HEALTH CARE"
DOCTOR = "Dr. Amal Mahmoud"
TEAM = ["Ahmed Hassan", "Maria Fayez", "Ahmed Hany", "Soty Nabih"]

# Filter dimension -> dataframe column
DIM_COL = {
    "Gender": "Gender",
    "Age Group": "Age Group",
    "Medical Condition": "Medical Condition",
    "Admission Type": "Admission Type",
    "Hospital": "Hospital",
    "Blood Type": "Blood Type",
    "Month": "Admission Month",
    "Insurance Provider": "Insurance Provider",
    "Medication": "Medication",
    "Test Results": "Test Results",
    "Billing Category": "Billing Category",
}
ALL_DIMS = list(DIM_COL) + ["date"]

# Which dimensions each page filters on (chart selections + sidebar widgets)
PAGE_DIMS = {
    "overview": ["Gender", "Age Group", "Medical Condition", "Admission Type",
                 "Hospital", "Blood Type", "Month", "date"],
    "medical": ["Medical Condition", "Insurance Provider", "Medication",
                "Test Results", "Hospital", "Billing Category"],
}
# Sidebar widgets per page: (dimension key, label)
PAGE_WIDGETS = {
    "overview": [("Gender", "Gender"), ("Age Group", "Age Group"),
                 ("Medical Condition", "Medical Condition"),
                 ("Admission Type", "Admission Type"), ("Hospital", "Hospital"),
                 ("date", "Admission Date")],
    "medical": [("Medical Condition", "Medical Condition"),
                ("Insurance Provider", "Insurance Provider"),
                ("Medication", "Medication"), ("Test Results", "Test Results"),
                ("Hospital", "Hospital"), ("Billing Category", "Billing Category")],
}
WIDGET_DIMS = {d for ws in PAGE_WIDGETS.values() for d, _ in ws if d != "date"}

NAV = [("cover", "🏠  Cover"), ("overview", "📊  Patient Overview"),
       ("medical", "💰  Medical & Financial")]

BLOOD_ORDER = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
BILLING_ORDER = ["Low", "Medium", "High"]
TEST_ORDER = ["Normal", "Abnormal", "Inconclusive"]

# =============================================================================
# 2. CUSTOM CSS
# =============================================================================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [data-testid="stApp"], [data-testid="stAppViewContainer"] {
  background: __LIGHT_GRAY__; font-family: __FONT__; color: __NAVY__;
}
/* remove Streamlit chrome so every pixel goes to the dashboard */
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], #MainMenu, footer { display: none !important; }
.block-container { padding: 0.7rem 1.1rem 0.3rem 1.1rem !important; max-width: 100% !important; }
[data-testid="stVerticalBlock"] { gap: 0.5rem; }
[data-testid="stHorizontalBlock"] { gap: 0.6rem; }
[data-testid="stMarkdownContainer"] p { margin: 0; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, __NAVY__ 0%, #0D2237 100%);
  width: 292px !important; min-width: 292px !important;
}
section[data-testid="stSidebar"] > div { width: 292px !important; }
[data-testid="stSidebarHeader"] { display: none !important; }
[data-testid="stSidebarUserContent"] { padding: 0.8rem 0.9rem 0.4rem 0.9rem !important; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.42rem; }
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
  color: #CFE8F5 !important; font-size: 12px; font-weight: 600; letter-spacing: .2px; }
section[data-testid="stSidebar"] div[data-baseweb="select"] > div:first-child {
  max-height: 62px; overflow-y: auto; border-radius: 10px; min-height: 38px; }
section[data-testid="stSidebar"] div[data-baseweb="input"] { border-radius: 10px; }
span[data-baseweb="tag"] { background-color: __BLUE__ !important; border-radius: 6px !important; }
span[data-baseweb="tag"] * { color: #fff !important; }
.brand { display:flex; align-items:center; gap:10px; padding: 2px 2px 8px 2px;
         border-bottom: 1px solid rgba(255,255,255,.14); margin-bottom: 4px; }
.brand-ico { width:38px; height:38px; border-radius:11px; display:flex; align-items:center;
             justify-content:center; font-size:20px;
             background: linear-gradient(135deg, __BLUE__, __TEAL__); }
.brand-t { color:#fff; font-weight:800; font-size:16px; letter-spacing:.8px; line-height:1.1; }
.brand-s { color:#9CC7DD; font-size:11px; }
.side-title { color:#7FB7D2; font-size:11px; font-weight:700; letter-spacing:1.4px; margin: 6px 0 0 2px; }

/* ---------- buttons ---------- */
.stButton > button[kind="secondary"], .stButton button[data-testid="stBaseButton-secondary"] {
  background: rgba(255,255,255,.07) !important; color:#EAF5FA !important;
  border: 1px solid rgba(255,255,255,.22) !important; border-radius: 10px !important;
  font-weight: 600; height: 38px; min-height: 38px; justify-content: flex-start; }
.stButton > button[kind="secondary"]:hover, .stButton button[data-testid="stBaseButton-secondary"]:hover {
  border-color: __TEAL__ !important; color:#fff !important; }
.stButton > button[kind="primary"], .stButton button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(90deg, __BLUE__, __TEAL__) !important; color:#fff !important;
  border: 0 !important; border-radius: 10px !important; font-weight: 700; height: 38px; min-height: 38px;
  justify-content: flex-start; box-shadow: 0 3px 10px rgba(33,150,201,.35); }

/* ---------- top bar ---------- */
.topbar { height: 56px; border-radius: 14px; padding: 0 16px; display:flex; align-items:center;
          justify-content: space-between; gap: 16px; overflow: hidden;
          background: linear-gradient(100deg, __NAVY__ 0%, #1B4F73 60%, __BLUE__ 130%);
          box-shadow: 0 4px 14px rgba(18,48,74,.18); }
.tb-left { display:flex; align-items:center; gap:12px; flex: 0 0 auto; }
.tb-ico { font-size: 22px; }
.tb-title { color:#fff; font-weight:800; font-size:18px; line-height:1.15; white-space:nowrap; }
.tb-sub { color:#A9D4E8; font-size:11.5px; white-space:nowrap; }
.tb-right { display:flex; align-items:center; gap:6px; flex-wrap:wrap; justify-content:flex-end;
            max-height: 48px; overflow: hidden; }
.tb-lab { color:#7FC4DE; font-size:10.5px; font-weight:700; letter-spacing:1.2px; margin-right:4px; }
.chip { background: rgba(255,255,255,.16); color:#fff; font-size:11.5px; border-radius: 999px;
        padding: 3px 10px; max-width: 280px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
        border: 1px solid rgba(255,255,255,.22); }
.chip b { color: __TEAL__; font-weight:700; }
.chip-none { background: rgba(32,184,165,.18); border-color: rgba(32,184,165,.5); }

/* ---------- KPI cards ---------- */
.kpi-row { display:flex; gap: 12px; }
.kpi { flex: 1 1 0; min-width: 0; height: 84px; background: __WHITE__; border-radius: 14px;
       display:flex; align-items:center; gap: 12px; padding: 0 14px; position: relative; overflow:hidden;
       box-shadow: 0 2px 10px rgba(18,48,74,.08); border: 1px solid #E3ECF3; }
.kpi::before { content:""; position:absolute; left:0; top:0; bottom:0; width:5px;
               background: linear-gradient(180deg, __BLUE__, __TEAL__); }
.kpi-ico { width:44px; height:44px; flex: 0 0 44px; border-radius: 12px; background: __LIGHT_BLUE__;
           display:flex; align-items:center; justify-content:center; font-size:22px; }
.kpi-body { min-width:0; }
.kpi-lab { font-size:11px; font-weight:700; letter-spacing:.8px; color:#5F7D93; text-transform:uppercase;
           white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.kpi-val { font-size:26px; font-weight:800; color: __NAVY__; line-height:1.15; white-space:nowrap; }
.kpi-sub { font-size:11px; color: __TEAL__; font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }

/* ---------- chart cards ---------- */
div[data-testid="stPlotlyChart"], .stPlotlyChart {
  background: __WHITE__; border-radius: 14px; overflow: hidden;
  box-shadow: 0 2px 10px rgba(18,48,74,.08); border: 1px solid #E3ECF3; }

/* ---------- cover page ---------- */
.hero { display:grid; grid-template-columns: 1.15fr 1fr; gap: 24px; border-radius: 26px; padding: 40px 48px;
        height: calc(100vh - 150px); min-height: 520px; max-height: 780px; overflow:hidden; position:relative;
        background: radial-gradient(circle at 85% 15%, rgba(32,184,165,.35) 0%, transparent 45%),
                    linear-gradient(135deg, __NAVY__ 0%, #1A5A82 58%, __BLUE__ 120%);
        box-shadow: 0 18px 50px rgba(18,48,74,.30); }
.hero-left { display:flex; flex-direction:column; justify-content:center; min-width:0; }
.hero-pill { align-self:flex-start; color:#CFF3EE; background: rgba(32,184,165,.22); border:1px solid rgba(32,184,165,.6);
             border-radius:999px; padding:6px 16px; font-size:12.5px; font-weight:700; letter-spacing:1.6px; }
.hero-title { color:#fff; font-weight:800; font-size: clamp(54px, 8.2vh, 96px); line-height:1.02; letter-spacing:2px; margin: 18px 0 10px 0; }
.hero-title span { color: __TEAL__; }
.hero-sub { color:#BFE0F0; font-size:17px; max-width: 560px; line-height:1.5; margin-bottom: 26px; }
.hero-doc { display:flex; align-items:center; gap:14px; background: rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.2);
            border-radius:16px; padding:12px 18px; align-self:flex-start; margin-bottom: 20px; }
.avatar { width:48px; height:48px; border-radius:50%; background: linear-gradient(135deg, __TEAL__, __BLUE__);
          display:flex; align-items:center; justify-content:center; color:#fff; font-weight:800; font-size:17px; }
.lab { color:#7FC4DE; font-size:11px; font-weight:700; letter-spacing:1.4px; }
.name { color:#fff; font-size:20px; font-weight:700; }
.team-lab { color:#7FC4DE; font-size:11px; font-weight:700; letter-spacing:1.4px; margin-bottom: 8px; }
.team { display:grid; grid-template-columns: 1fr 1fr; gap: 10px; max-width: 520px; }
.member { display:flex; align-items:center; gap:10px; color:#fff; font-weight:600; font-size:15px;
          background: rgba(255,255,255,.09); border-radius:12px; padding:9px 12px; border:1px solid rgba(255,255,255,.14); }
.ini { width:30px; height:30px; border-radius:50%; background: __BLUE__; display:flex; align-items:center;
       justify-content:center; font-size:12px; font-weight:800; color:#fff; flex: 0 0 30px; }
.hero-right { display:flex; flex-direction:column; align-items:center; justify-content:center; gap: 22px; min-width:0; }
.cross { width: 170px; height: 170px; border-radius: 50%; flex: 0 0 170px;
         background: linear-gradient(#fff,#fff) center/52% 17% no-repeat,
                     linear-gradient(#fff,#fff) center/17% 52% no-repeat,
                     linear-gradient(135deg, __TEAL__, __BLUE__);
         box-shadow: 0 0 0 14px rgba(255,255,255,.08), 0 0 0 30px rgba(255,255,255,.05), 0 12px 40px rgba(0,0,0,.25);
         animation: pulse 3.2s ease-in-out infinite; }
@keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.045); } }
.ecg { width:100%; height: 80px; background-repeat: repeat-x; background-position: center; background-size: 400px 80px; opacity:.9; }
.stats { display:grid; grid-template-columns: 1fr 1fr; gap: 12px; width: 100%; max-width: 460px; }
.stat { background: rgba(255,255,255,.11); border:1px solid rgba(255,255,255,.2); border-radius:16px; padding: 12px 16px; }
.stat-v { color:#fff; font-size:26px; font-weight:800; line-height:1.1; }
.stat-l { color:#A9D4E8; font-size:11.5px; font-weight:600; letter-spacing:.6px; text-transform: uppercase; }
</style>
"""

COVER_ONLY_CSS = """
<style>
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] { display: none !important; }
</style>
"""


def inject_css() -> None:
    """Inject the global stylesheet (colour tokens are substituted in)."""
    tokens = {"__NAVY__": NAVY, "__BLUE__": BLUE, "__TEAL__": TEAL, "__LIGHT_BLUE__": LIGHT_BLUE,
              "__WHITE__": WHITE, "__LIGHT_GRAY__": LIGHT_GRAY, "__FONT__": FONT}
    css = CSS
    for k, v in tokens.items():
        css = css.replace(k, v)
    st.markdown(css, unsafe_allow_html=True)


def one_line(markup: str) -> str:
    """Collapse HTML to one line. Markdown treats 4-space-indented lines or blank
    lines as code blocks, which would break our HTML cards."""
    return " ".join(line.strip() for line in markup.strip().splitlines() if line.strip())


# =============================================================================
# 3. DATA LAYER  (load -> clean -> metadata)
# =============================================================================
def _clean_text(s: pd.Series) -> pd.Series:
    """Fill missing values, trim and collapse repeated whitespace."""
    return (s.fillna("Unknown").astype(str).str.strip()
             .str.replace(r"\s+", " ", regex=True).replace({"": "Unknown", "nan": "Unknown"}))


def _parse_dates(s: pd.Series) -> pd.Series:
    """Parse day-first dates such as '31/01/2024' and '7/2/2024'."""
    out = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    bad = out.isna() & s.notna()
    if bad.any():  # fall back to a flexible parser for odd rows
        out.loc[bad] = pd.to_datetime(s[bad], dayfirst=True, errors="coerce")
    return out


def clean_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Return a typed, cleaned copy of the raw healthcare dataframe."""
    df = raw.copy()
    df.columns = [c.strip() for c in df.columns]
    df = df.drop_duplicates().reset_index(drop=True)

    text_cols = ["Name", "Gender", "Blood Type", "Medical Condition", "Doctor", "Insurance Provider",
                 "Billing Category", "Admission Type", "Medication", "Test Results", "Hospital", "Age Group"]
    for c in text_cols:
        df[c] = _clean_text(df[c])

    # dates
    df["Date of Admission"] = _parse_dates(df["Date of Admission"])
    df["Discharge Date"] = _parse_dates(df["Discharge Date"])

    # numerics (strip currency symbols / separators before converting)
    def to_num(s: pd.Series) -> pd.Series:
        if pd.api.types.is_numeric_dtype(s):
            return pd.to_numeric(s, errors="coerce")
        return pd.to_numeric(s.astype(str).str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce")

    df["Age"] = to_num(df["Age"])
    df["Billing Amount"] = to_num(df["Billing Amount"])
    df["Duration of Stay"] = to_num(df["Duration of Stay"])
    # a missing stay length can be recovered from the two dates
    gap = (df["Discharge Date"] - df["Date of Admission"]).dt.days
    df["Duration of Stay"] = df["Duration of Stay"].fillna(gap)

    # derived columns
    df["Admission Month"] = df["Date of Admission"].dt.strftime("%Y-%m")
    # The file has no patient ID and names repeat across different people, so a
    # patient is identified by name + gender + blood type + age.
    key = (df["Name"].str.lower() + "|" + df["Gender"] + "|" + df["Blood Type"] + "|"
           + df["Age"].astype("Int64").astype(str))
    df["PatientID"] = pd.factorize(key)[0]
    return df


def _ordered(values, preferred=None):
    vals = sorted(set(values))
    if preferred:
        return [v for v in preferred if v in vals] + [v for v in vals if v not in preferred]
    return vals


@st.cache_resource(show_spinner="Loading healthcare data…")
def get_data():
    """Load + clean the CSV once and compute dataset-level metadata."""
    df = clean_data(pd.read_csv(DATA_PATH))
    options = {d: _ordered(df[c].dropna().unique()) for d, c in DIM_COL.items() if d != "Month"}
    options["Blood Type"] = _ordered(df["Blood Type"].unique(), BLOOD_ORDER)
    options["Billing Category"] = _ordered(df["Billing Category"].unique(), BILLING_ORDER)
    options["Test Results"] = _ordered(df["Test Results"].unique(), TEST_ORDER)
    top_hosp = df["Hospital"].value_counts().head(TOP_N_HOSPITALS).index.tolist()
    periods = pd.period_range(df["Date of Admission"].min(), df["Date of Admission"].max(), freq="M")
    meta = {
        "options": options,
        "hospital_options": sorted(top_hosp),
        "n_patients": int(df["PatientID"].nunique()),
        "n_admissions": int(len(df)),
        "n_hospitals": int(df["Hospital"].nunique()),
        "n_conditions": int(df["Medical Condition"].nunique()),
        "total_billing": float(df["Billing Amount"].sum()),
        "n_abnormal": int((df["Test Results"] == "Abnormal").sum()),
        "date_min": df["Date of Admission"].min().date(),
        "date_max": df["Date of Admission"].max().date(),
        "month_labels": [p.strftime("%Y-%m") for p in periods],
        "month_dates": [p.to_timestamp() for p in periods],
    }
    return df, meta


# =============================================================================
# 4. SESSION STATE & CALLBACKS
# =============================================================================
def init_state() -> None:
    """Create the shared filter state once per browser session."""
    ss = st.session_state
    ss.setdefault("page", "cover")
    if "flt" not in ss:
        ss["flt"] = {d: [] for d in DIM_COL}
        ss["flt"]["date"] = None


def go_to(page: str) -> None:
    st.session_state["page"] = page


def set_filter(dim: str, values: list) -> None:
    """Single entry point used by chart selections: updates the filter state
    AND the matching sidebar widget (if any) so both always agree."""
    st.session_state["flt"][dim] = list(values)
    if dim in WIDGET_DIMS:
        st.session_state[f"w_{dim}"] = list(values)


def reset_filters() -> None:
    """Clear every filter and chart selection."""
    _, meta = get_data()
    flt = {d: [] for d in DIM_COL}
    flt["date"] = None
    st.session_state["flt"] = flt
    for d in WIDGET_DIMS:
        st.session_state[f"w_{d}"] = []
    st.session_state["w_date"] = (meta["date_min"], meta["date_max"])


def _dig(obj, *names):
    """Read nested values from Streamlit's dict-or-attribute selection objects."""
    for n in names:
        if obj is None:
            return None
        try:
            obj = obj[n]
        except (KeyError, TypeError, IndexError, AttributeError):
            obj = getattr(obj, n, None)
    return obj


def extract_selected(selection_points, point_indices, cats) -> list[str]:
    """Turn Plotly selection-event points into a list of category labels.
    Primary source: the category stored in each point's customdata.
    Fallback: the point index into the chart's category list."""
    out: list[str] = []
    for p in selection_points or []:
        cd = _dig(p, "customdata")
        if isinstance(cd, (list, tuple)):
            cd = cd[0] if cd else None
        if cd is None:
            idx = _dig(p, "point_index")
            if idx is None:
                idx = _dig(p, "point_number")
            cd = cats[idx] if isinstance(idx, int) and 0 <= idx < len(cats) else None
        if cd is not None and str(cd) not in out:
            out.append(str(cd))
    if not out:
        for idx in point_indices or []:
            if isinstance(idx, int) and 0 <= idx < len(cats) and cats[idx] not in out:
                out.append(cats[idx])
    return out


def next_selection(current: list[str], clicked: list[str]) -> list[str]:
    """Selection rules: nothing clicked -> clear; clicking the only selected
    item again -> clear (toggle off); otherwise the clicked/boxed items win."""
    if not clicked:
        return []
    if len(clicked) == 1 and set(clicked) == set(current):
        return []
    return clicked


def on_chart_select(chart_key: str, chart_id: str, dim: str) -> None:
    """Callback fired by st.plotly_chart when the user clicks / box-selects."""
    state = st.session_state.get(chart_key)
    points = _dig(state, "selection", "points")
    indices = _dig(state, "selection", "point_indices")
    cats = st.session_state.get(f"cats_{chart_id}", [])
    clicked = extract_selected(points, indices, cats)
    current = list(st.session_state["flt"].get(dim, []))
    set_filter(dim, next_selection(current, clicked))


# =============================================================================
# 5. FILTER LOGIC
# =============================================================================
def apply_filters(df: pd.DataFrame, flt: dict, dims: list[str], exclude=()) -> pd.DataFrame:
    """Apply all active filters of `dims` (except `exclude`) with AND logic."""
    mask = None
    for d in dims:
        if d in exclude:
            continue
        m = None
        if d == "date":
            rng = flt.get("date")
            if rng:
                m = (df["Date of Admission"] >= pd.Timestamp(rng[0])) & \
                    (df["Date of Admission"] <= pd.Timestamp(rng[1]))
        elif flt.get(d):
            m = df[DIM_COL[d]].isin(flt[d])
        if m is not None:
            mask = m if mask is None else (mask & m)
    return df if mask is None else df[mask]


def active_chips(flt: dict, dims: list[str]) -> list[tuple[str, str]]:
    """(label, text) pairs describing every active filter of the page."""
    chips = []
    for d in dims:
        if d == "date":
            if flt.get("date"):
                a, b = flt["date"]
                chips.append(("Admission Date", f"{a:%Y-%m-%d} → {b:%Y-%m-%d}"))
        elif flt.get(d):
            vals = flt[d]
            chips.append((d, ", ".join(vals) if len(vals) <= 2 else f"{len(vals)} selected"))
    return chips


# =============================================================================
# 6. FORMATTING + UI COMPONENTS
# =============================================================================
def fmt_int(v) -> str:
    return "–" if pd.isna(v) else f"{v:,.0f}"


def fmt_money(v) -> str:
    if pd.isna(v):
        return "–"
    if abs(v) >= 1e9:
        return f"${v / 1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"${v / 1e6:.2f}M"
    return f"${v:,.0f}"


def fmt_money_short(v) -> str:
    return "–" if pd.isna(v) else (f"${v / 1e6:.1f}M" if abs(v) >= 1e6 else f"${v:,.0f}")


def pct(part, whole) -> str:
    return "–" if not whole else f"{part / whole:.1%}"


def topbar(icon: str, title: str, subtitle: str, chips: list[tuple[str, str]]) -> None:
    """Navy header bar with the page title and the list of active filters."""
    if chips:
        chip_html = "".join(
            f'<span class="chip" title="{html.escape(v)}"><b>{html.escape(k)}:</b> {html.escape(v)}</span>'
            for k, v in chips)
    else:
        chip_html = '<span class="chip chip-none">No active filters – showing all data</span>'
    st.markdown(one_line(f"""
        <div class="topbar">
          <div class="tb-left"><span class="tb-ico">{icon}</span>
            <div><div class="tb-title">{html.escape(title)}</div><div class="tb-sub">{html.escape(subtitle)}</div></div></div>
          <div class="tb-right"><span class="tb-lab">ACTIVE FILTERS</span>{chip_html}</div>
        </div>"""), unsafe_allow_html=True)


def kpi_row(items: list[tuple[str, str, str, str]]) -> None:
    """Render KPI cards. items = (icon, label, value, sub-text)."""
    cards = "".join(
        f'<div class="kpi"><div class="kpi-ico">{ico}</div><div class="kpi-body">'
        f'<div class="kpi-lab">{html.escape(lab)}</div><div class="kpi-val">{val}</div>'
        f'<div class="kpi-sub">{html.escape(sub)}</div></div></div>'
        for ico, lab, val, sub in items)
    st.markdown(f'<div class="kpi-row">{cards}</div>', unsafe_allow_html=True)


# =============================================================================
# 7. CHARTS (Plotly Express / Graph Objects, with selection support)
# =============================================================================
def style_fig(fig: go.Figure, title: str) -> go.Figure:
    """Common look for every chart: clean white card, navy title, selection on."""
    fig.update_layout(
        title=dict(text=f"<b>{title}</b>", x=0.03, xanchor="left", y=0.955, yanchor="top",
                   font=dict(size=14, color=NAVY, family=FONT)),
        height=CHART_H, margin=dict(l=14, r=14, t=50, b=14),
        paper_bgcolor=WHITE, plot_bgcolor=WHITE, showlegend=False,
        font=dict(family=FONT, size=11, color=NAVY),
        hovermode="closest", clickmode="event+select", dragmode="select", bargap=0.3,
        hoverlabel=dict(bgcolor=NAVY, font=dict(color="white", family=FONT, size=12)),
    )
    return fig


def empty_fig(title: str) -> go.Figure:
    fig = style_fig(go.Figure(), title)
    fig.add_annotation(text="No data for the current filters", x=0.5, y=0.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(size=13, color="#7A93A6"))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def selection_styles(cats: list[str], selected: set[str]) -> tuple[list[str], list[str]]:
    """Bar fill + outline colours: teal+navy outline for selected, faded for the rest."""
    if not selected:
        return [BLUE] * len(cats), ["rgba(0,0,0,0)"] * len(cats)
    fills = [TEAL if c in selected else FADED for c in cats]
    lines = [NAVY if c in selected else "rgba(0,0,0,0)" for c in cats]
    return fills, lines


def show_chart(fig: go.Figure, chart_id: str, dim: str, cats: list[str]) -> None:
    """Draw a chart with Plotly selection events wired to the shared filter state.
    The widget key includes a hash of the chart's own selection, so Plotly's internal
    selection never drifts from the filter state (e.g. after Reset or sidebar changes)."""
    sel = st.session_state["flt"].get(dim) or []
    sig = hashlib.md5("|".join(sorted(sel)).encode("utf-8")).hexdigest()[:8]
    key = f"chart_{chart_id}_{sig}"
    st.session_state[f"cats_{chart_id}"] = list(cats)  # used to resolve clicked points
    st.plotly_chart(
        fig, use_container_width=True, theme=None, key=key,
        on_select=partial(on_chart_select, key, chart_id, dim),
        selection_mode=("points", "box"),
        config={"displayModeBar": False},
    )


def bar_chart(chart_id: str, dim: str, series: pd.Series, title: str, value_fmt, hover_label: str,
              horizontal: bool = False, show_pct: bool = False, extra: dict | None = None) -> None:
    """Generic categorical bar chart. `series` is indexed by category."""
    cats = [str(c) for c in series.index]
    raw = series.astype(float)
    if not cats or raw.fillna(0).sum() == 0:
        show_chart(empty_fig(title), chart_id, dim, cats)
        return
    selected = set(st.session_state["flt"].get(dim) or [])
    vals = raw.fillna(0).tolist()
    total = sum(vals)
    labels = []
    for v, r in zip(vals, raw):
        if pd.isna(r):
            labels.append("–")
        elif show_pct and total:
            labels.append(f"{value_fmt(v)} ({v / total:.0%})")
        else:
            labels.append(value_fmt(v))
    extras = [(extra or {}).get(c, "") for c in cats]
    data = pd.DataFrame({"cat": cats, "val": vals, "label": labels, "extra": extras})
    fills, lines = selection_styles(cats, selected)
    hi = max(vals) * (1.32 if horizontal else 1.22)

    hover = ("<b>%{customdata[0]}</b><br>" + hover_label + ": <b>%{text}</b>%{customdata[1]}<extra></extra>")
    if horizontal:
        fig = px.bar(data, x="val", y="cat", orientation="h", text="label",
                     custom_data=["cat", "extra"], template="plotly_white")
        fig.update_xaxes(visible=False, range=[0, hi], fixedrange=True)
        fig.update_yaxes(type="category", autorange="reversed", title=None, showgrid=False, automargin=True,
                         categoryorder="array", categoryarray=cats, tickfont=dict(size=11))
    else:
        fig = px.bar(data, x="cat", y="val", text="label", custom_data=["cat", "extra"], template="plotly_white")
        fig.update_yaxes(visible=False, range=[0, hi], fixedrange=True)
        fig.update_xaxes(type="category", title=None, showgrid=False, automargin=True, showline=True,
                         linecolor="#D5E2EC", categoryorder="array", categoryarray=cats, tickfont=dict(size=11))
    fig.update_traces(marker_color=fills, marker_line_color=lines, marker_line_width=2,
                      textposition="outside", cliponaxis=False, hovertemplate=hover,
                      textfont=dict(size=11, color=NAVY))
    style_fig(fig, title)
    show_chart(fig, chart_id, dim, cats)


def month_chart(chart_id: str, view: pd.DataFrame, meta: dict, title: str) -> None:
    """Monthly admissions line chart (click a point or box-select a range of months)."""
    dim = "Month"
    labels, dates = meta["month_labels"], meta["month_dates"]
    counts = view.groupby("Admission Month").size().reindex(labels, fill_value=0)
    if counts.sum() == 0:
        show_chart(empty_fig(title), chart_id, dim, labels)
        return
    selected = set(st.session_state["flt"].get(dim) or [])
    data = pd.DataFrame({"date": dates, "month": labels, "val": counts.values})
    colors = [(TEAL if m in selected else (FADED if selected else BLUE)) for m in labels]
    sizes = [11 if m in selected else 6 for m in labels]
    fig = px.line(data, x="date", y="val", custom_data=["month"], markers=True, template="plotly_white")
    fig.update_traces(line=dict(color=BLUE, width=2.5), marker=dict(color=colors, size=sizes,
                      line=dict(color=NAVY if selected else WHITE, width=1.2)),
                      fill="tozeroy", fillcolor="rgba(33,150,201,0.10)",
                      hovertemplate="<b>%{x|%b %Y}</b><br>Admissions: <b>%{y:,}</b><extra></extra>")
    fig.update_xaxes(title=None, showgrid=False, tickformat="%b %Y", dtick="M6", showline=True,
                     linecolor="#D5E2EC", fixedrange=True)
    fig.update_yaxes(title=None, gridcolor="#EDF2F6", zeroline=False, rangemode="tozero", fixedrange=True)
    style_fig(fig, title)
    show_chart(fig, chart_id, dim, labels)


def count_series(view: pd.DataFrame, dim: str, metric: str, all_cats: list[str]) -> pd.Series:
    """Aggregate a metric per category of `dim`, keeping every category (zeros included)."""
    g = view.groupby(DIM_COL[dim])
    if metric == "patients":
        s = g["PatientID"].nunique()
    elif metric == "admissions":
        s = g.size()
    elif metric == "billing":
        s = g["Billing Amount"].sum()
    elif metric == "los":
        s = g["Duration of Stay"].mean()
    else:
        raise ValueError(metric)
    return s.reindex(all_cats) if metric == "los" else s.reindex(all_cats, fill_value=0)


# =============================================================================
# 8. SIDEBAR (navigation + filters)
# =============================================================================
def render_sidebar(page: str, meta: dict) -> None:
    flt = st.session_state["flt"]
    with st.sidebar:
        st.markdown(one_line(f"""
            <div class="brand"><div class="brand-ico">🩺</div>
            <div><div class="brand-t">{PROJECT_TITLE}</div><div class="brand-s">Analytics Dashboard</div></div></div>"""),
                    unsafe_allow_html=True)
        for pid, label in NAV:
            st.button(label, key=f"nav_{pid}", type="primary" if page == pid else "secondary",
                      use_container_width=True, on_click=go_to, args=(pid,))
        st.markdown('<div class="side-title">FILTERS</div>', unsafe_allow_html=True)

        for dim, label in PAGE_WIDGETS[page]:
            wkey = f"w_{dim}"
            if dim == "date":
                # keep the saved range when coming back to this page
                if wkey not in st.session_state:
                    st.session_state[wkey] = flt["date"] or (meta["date_min"], meta["date_max"])
                rng = st.date_input(label, min_value=meta["date_min"], max_value=meta["date_max"],
                                    key=wkey, format="YYYY-MM-DD")
                if isinstance(rng, (list, tuple)) and len(rng) == 2:   # ignore half-picked ranges
                    full = (rng[0] == meta["date_min"] and rng[1] == meta["date_max"])
                    flt["date"] = None if full else (rng[0], rng[1])
                continue
            options = list(meta["hospital_options"] if dim == "Hospital" else meta["options"][dim])
            options += [v for v in flt[dim] if v not in options]       # keep chart-selected values valid
            if wkey not in st.session_state:
                st.session_state[wkey] = [v for v in flt[dim] if v in options]
            help_txt = (f"Lists the {TOP_N_HOSPITALS} busiest hospitals (of {meta['n_hospitals']:,}). "
                        "Click a bar in 'Hospital Comparison' to filter any other hospital."
                        if dim == "Hospital" else None)
            flt[dim] = st.multiselect(label, options, key=wkey, placeholder="All", help=help_txt)
        st.button("↺  Reset Filters", key="btn_reset", on_click=reset_filters, use_container_width=True)


# =============================================================================
# 9. PAGES
# =============================================================================
def page_cover(df: pd.DataFrame, meta: dict) -> None:
    """Page 1 - medical-themed cover with real dataset statistics."""
    ecg_svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='400' height='80' viewBox='0 0 400 80'>"
               "<path d='M0 40 H70 L82 40 L92 12 L106 68 L120 24 L130 40 H250 L262 40 L272 12 L286 68 "
               "L300 24 L310 40 H400' fill='none' stroke='#20B8A5' stroke-width='3' "
               "stroke-linecap='round' stroke-linejoin='round'/></svg>")
    ecg_url = "data:image/svg+xml;utf8," + quote(ecg_svg)
    initials = lambda n: "".join(w[0] for w in n.split()[:2]).upper()
    members = "".join(f'<div class="member"><span class="ini">{initials(m)}</span>{html.escape(m)}</div>' for m in TEAM)
    years = f"{meta['date_min'].year}–{meta['date_max'].year}"
    stats = [(f"{meta['n_patients']:,}", "Patients"), (f"{meta['n_admissions']:,}", "Admissions"),
             (f"{meta['n_hospitals']:,}", "Hospitals"), (years, "Period covered")]
    stat_html = "".join(f'<div class="stat"><div class="stat-v">{v}</div><div class="stat-l">{l}</div></div>'
                        for v, l in stats)
    st.markdown(one_line(f"""
        <div class="hero">
          <div class="hero-left">
            <div class="hero-pill">🩺 HEALTHCARE ANALYTICS PROJECT</div>
            <div class="hero-title">HEALTH<br><span>CARE</span></div>
            <div class="hero-sub">An interactive analytics dashboard exploring patient admissions,
              medical conditions, hospital performance and billing.</div>
            <div class="hero-doc"><div class="avatar">AM</div>
              <div><div class="lab">DOCTOR</div><div class="name">{html.escape(DOCTOR)}</div></div></div>
            <div class="team-lab">TEAM MEMBERS</div>
            <div class="team">{members}</div>
          </div>
          <div class="hero-right">
            <div class="cross"></div>
            <div class="ecg" style="background-image:url('{ecg_url}')"></div>
            <div class="stats">{stat_html}</div>
          </div>
        </div>"""), unsafe_allow_html=True)
    _, mid, _ = st.columns([2, 1.3, 2])
    with mid:
        st.button("▶  Start Dashboard", key="start", type="primary", use_container_width=True,
                  on_click=go_to, args=("overview",))


def page_overview(df: pd.DataFrame, meta: dict) -> None:
    """Page 2 - Patient Overview."""
    flt, dims, opts = st.session_state["flt"], PAGE_DIMS["overview"], meta["options"]
    cur = apply_filters(df, flt, dims)                       # for KPIs: every filter applies
    view = lambda d: apply_filters(df, flt, dims, exclude=(d,))   # for charts: all but own dimension

    topbar("📊", "Patient Overview", f"{len(cur):,} admissions in the current view", active_chips(flt, dims))

    n_pat = cur["PatientID"].nunique()
    kpi_row([
        ("🧑‍⚕️", "Total Patients", fmt_int(n_pat), f"{pct(n_pat, meta['n_patients'])} of all patients"),
        ("🎂", "Average Age", "–" if cur.empty else f"{cur['Age'].mean():.1f} yrs",
         "" if cur.empty else f"Median {cur['Age'].median():.0f} yrs"),
        ("🛏️", "Avg Length of Stay", "–" if cur.empty else f"{cur['Duration of Stay'].mean():.1f} days",
         "per admission"),
        ("🏥", "Total Admissions", fmt_int(len(cur)), f"{pct(len(cur), meta['n_admissions'])} of all admissions"),
    ])

    r1 = st.columns(3)
    with r1[0]:
        bar_chart("gender", "Gender", count_series(view("Gender"), "Gender", "patients", opts["Gender"]),
                  "Gender Distribution", fmt_int, "Patients", show_pct=True)
    with r1[1]:
        bar_chart("age", "Age Group", count_series(view("Age Group"), "Age Group", "patients", opts["Age Group"]),
                  "Patients by Age Group", fmt_int, "Patients")
    with r1[2]:
        s = count_series(view("Medical Condition"), "Medical Condition", "patients", opts["Medical Condition"])
        bar_chart("cond", "Medical Condition", s.sort_values(ascending=False, kind="stable"),
                  "Patients by Medical Condition", fmt_int, "Patients", horizontal=True)

    r2 = st.columns([1, 1, 2])
    with r2[0]:
        s = count_series(view("Admission Type"), "Admission Type", "admissions", opts["Admission Type"])
        bar_chart("admtype", "Admission Type", s.sort_values(ascending=False, kind="stable"),
                  "Admissions by Admission Type", fmt_int, "Admissions", horizontal=True, show_pct=True)
    with r2[1]:
        bar_chart("blood", "Blood Type", count_series(view("Blood Type"), "Blood Type", "patients", opts["Blood Type"]),
                  "Patients by Blood Type", fmt_int, "Patients")
    with r2[2]:
        month_chart("month", view("Month"), meta, "Monthly Admission Trend")


def page_medical(df: pd.DataFrame, meta: dict) -> None:
    """Page 3 - Medical & Financial."""
    flt, dims, opts = st.session_state["flt"], PAGE_DIMS["medical"], meta["options"]
    cur = apply_filters(df, flt, dims)
    view = lambda d: apply_filters(df, flt, dims, exclude=(d,))

    topbar("💰", "Medical & Financial", f"{len(cur):,} admissions in the current view", active_chips(flt, dims))

    total_bill = cur["Billing Amount"].sum()
    n_abn = int((cur["Test Results"] == "Abnormal").sum())
    kpi_row([
        ("💵", "Total Billing", fmt_money(total_bill), f"{pct(total_bill, meta['total_billing'])} of all billing"),
        ("🧾", "Average Billing", "–" if cur.empty else fmt_money(cur["Billing Amount"].mean()), "per admission"),
        ("🏥", "Total Hospitals", fmt_int(cur["Hospital"].nunique()), f"of {meta['n_hospitals']:,} hospitals"),
        ("🩺", "Medical Conditions", fmt_int(cur["Medical Condition"].nunique()), f"of {meta['n_conditions']} conditions"),
        ("🧪", "Abnormal Test Results", fmt_int(n_abn), f"{pct(n_abn, len(cur))} of tests in view"),
    ])

    def top_sorted(dim, metric):
        s = count_series(view(dim), dim, metric, opts[dim])
        return s.sort_values(ascending=False, kind="stable")

    r1 = st.columns(4)
    with r1[0]:
        bar_chart("bill_cond", "Medical Condition", top_sorted("Medical Condition", "billing"),
                  "Billing by Medical Condition", fmt_money_short, "Total billing", horizontal=True)
    with r1[1]:
        bar_chart("bill_ins", "Insurance Provider", top_sorted("Insurance Provider", "billing"),
                  "Billing by Insurance Provider", fmt_money_short, "Total billing", horizontal=True)
    with r1[2]:
        bar_chart("meds", "Medication", top_sorted("Medication", "patients"),
                  "Patients by Medication", fmt_int, "Patients", horizontal=True)
    with r1[3]:
        bar_chart("tests", "Test Results",
                  count_series(view("Test Results"), "Test Results", "admissions", opts["Test Results"]),
                  "Test Results Distribution", fmt_int, "Tests", show_pct=True)

    r2 = st.columns(3)
    with r2[0]:
        s = count_series(view("Medical Condition"), "Medical Condition", "los", opts["Medical Condition"])
        bar_chart("los_cond", "Medical Condition", s.sort_values(ascending=False, kind="stable"),
                  "Avg Length of Stay by Condition (days)", lambda v: f"{v:.1f}", "Avg stay", horizontal=True)
    with r2[1]:
        hv = view("Hospital")
        s = hv.groupby("Hospital")["PatientID"].nunique()
        s = s.reset_index().sort_values(["PatientID", "Hospital"], ascending=[False, True]).set_index("Hospital")["PatientID"]
        top = s.head(10)
        for h in flt.get("Hospital", []):                      # keep selected hospitals visible
            if h not in top.index:
                top.loc[h] = s.get(h, 0)
        stats = hv.groupby("Hospital").agg(bill=("Billing Amount", "mean"), los=("Duration of Stay", "mean"))
        extra = {h: f"<br>Avg billing: {fmt_money(stats.loc[h, 'bill'])}<br>Avg stay: {stats.loc[h, 'los']:.1f} days"
                 for h in top.index if h in stats.index}
        bar_chart("hosp", "Hospital", top, "Hospital Comparison · Top 10 by Patients", fmt_int, "Patients",
                  horizontal=True, extra=extra)
    with r2[2]:
        bar_chart("billcat", "Billing Category",
                  count_series(view("Billing Category"), "Billing Category", "admissions", opts["Billing Category"]),
                  "Billing Category Distribution", fmt_int, "Admissions", show_pct=True)


# =============================================================================
# 10. MAIN
# =============================================================================
def main() -> None:
    st.set_page_config(page_title="HEALTH CARE · Analytics Dashboard", page_icon="🩺", layout="wide",
                       initial_sidebar_state="expanded")
    inject_css()
    if not DATA_PATH.exists():
        st.error(f"Dataset not found: {DATA_PATH}")
        st.stop()
    init_state()
    df, meta = get_data()
    page = st.session_state["page"]

    if page == "cover":
        st.markdown(COVER_ONLY_CSS, unsafe_allow_html=True)
        page_cover(df, meta)
        return
    render_sidebar(page, meta)
    (page_overview if page == "overview" else page_medical)(df, meta)


if __name__ == "__main__":
    main()
