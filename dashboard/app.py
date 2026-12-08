"""SmartFarm dashboard: theme, grouped navigation and farm settings.

Run with:  streamlit run dashboard/app.py
Each page lives in views/. Backend access (HTTP API or in-process) is handled
by farm_core, so the laptop two-process setup and single-process hosting both
work unchanged.
"""

import streamlit as st

st.set_page_config(
    page_title="SmartFarm",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="auto",
)

import farm_core  # noqa: E402
from ui import components as c, state, theme  # noqa: E402
from ui.icons import BRAND_MARK, icon  # noqa: E402
from ui.labels import CROP_NAMES, LANGUAGES, esc  # noqa: E402

theme.inject()

PAGES = {
    "dashboard": st.Page("views/dashboard.py", title="Dashboard",
                         icon=":material/space_dashboard:", default=True),
    "scanner": st.Page("views/scanner.py", title="AI Disease Detection",
                       icon=":material/center_focus_strong:", url_path="disease-detection"),
    "history": st.Page("views/history.py", title="Diagnosis History",
                       icon=":material/history:", url_path="diagnosis-history"),
    "risks": st.Page("views/risks.py", title="Environmental Risks",
                     icon=":material/thunderstorm:", url_path="environmental-risks"),
    "plan": st.Page("views/recommendations.py", title="Farmer Recommendations",
                    icon=":material/checklist:", url_path="recommendations"),
    "analytics": st.Page("views/analytics.py", title="Sensor Analytics",
                         icon=":material/monitoring:", url_path="sensor-analytics"),
}

NAV_GROUPS = [
    ("Overview", ["dashboard"]),
    ("Crop health", ["scanner", "history"]),
    ("Field intelligence", ["risks", "plan", "analytics"]),
]

current = st.navigation(list(PAGES.values()), position="hidden")

with st.sidebar:
    c.render(
        f'<div class="sf-brand">{BRAND_MARK}<div>'
        '<div class="sf-brand-name">SmartFarm</div>'
        '<div class="sf-brand-sub">Field station</div></div></div>'
    )

    for group, keys in NAV_GROUPS:
        with st.container(gap="xxsmall"):
            c.render(f'<div class="sf-nav-label">{esc(group)}</div>')
            for key in keys:
                with st.container(key=f"nav_{key}"):
                    st.page_link(PAGES[key])

    with st.container(gap="small"):
        c.render('<div class="sf-nav-label">Farm settings</div>')
        try:
            crop_options = state.crops()
        except farm_core.BackendError:
            crop_options = list(CROP_NAMES)
        st.selectbox("Crop", crop_options, key="crop",
                     format_func=lambda c: CROP_NAMES.get(c, str(c).title()))
        st.selectbox("Advisory language", list(LANGUAGES), key="lang",
                     format_func=lambda code: LANGUAGES.get(code, code))
        st.toggle("Live sensor feed", key="live",
                  help="Takes a new reading every 5 seconds on the Dashboard "
                       "and Sensor Analytics pages.")

    connection = "Connected to the farm API" if farm_core.mode() == "http" else "Model and rules run on this server"
    c.render(
        '<div class="sf-station">'
        f'<div class="sf-station-row"><b>{icon("radio", 15)} Field station online</b><span class="sf-dot"></span></div>'
        f"<div>{esc(connection)}</div>"
        "<div>Sensor values are simulated for this demo.</div>"
        "</div>"
    )

active = next((k for k, p in PAGES.items() if p.title == current.title), "dashboard")
st.html(
    "<style>"
    f'div.st-key-nav_{active} [data-testid="stPageLink-NavLink"] {{'
    "background: rgba(255,255,255,.10) !important;"
    "box-shadow: inset 3px 0 0 #E0A00A; }}"
    f'div.st-key-nav_{active} [data-testid="stPageLink-NavLink"] span {{ color: #FFFFFF !important; font-weight: 650 !important; }}'
    "</style>"
)

current.run()
