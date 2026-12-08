"""Diagnosis history: every scan, what it found, and how sure the model was."""

import pandas as pd
import streamlit as st

import farm_core
from ui import charts
from ui import components as c
from ui import state
from ui.labels import HEALTH_LABEL, esc, fmt_num

c.render(c.page_header(
    "Crop health", "history", "Diagnosis history",
    "Every leaf the model has checked, what it found and how sure it was.",
))

try:
    items = state.diagnoses(500)
except farm_core.BackendError as exc:
    c.render(c.error_card("Can't load the diagnosis history", str(exc)))
    st.stop()

if not items:
    with st.container(key="card_empty"):
        c.render(c.empty_state("scan", "No scans yet",
                               "Scan your first leaf and every result will be kept here."))
        st.page_link("views/scanner.py", label="Scan a leaf", icon=":material/center_focus_strong:")
    st.stop()

frame = pd.DataFrame(items)
frame["status_label"] = frame["status"].map(lambda s: HEALTH_LABEL.get(s, s))
frame["finding"] = frame["crop"] + " · " + frame["condition"]

# One filter row scopes everything below it.
f1, f2 = st.columns([1.4, 1], gap="medium", vertical_alignment="bottom")
with f1:
    query = st.text_input("Search findings", placeholder="Search by crop or condition, e.g. rust",
                          key="hist_query", label_visibility="collapsed")
with f2:
    statuses = st.pills("Health", ["Healthy", "Needs attention", "Unhealthy"],
                        selection_mode="multi", key="hist_status", label_visibility="collapsed")

view = frame
if query:
    needle = query.strip().lower()
    view = view[view["finding"].str.lower().str.contains(needle, regex=False)]
if statuses:
    view = view[view["status_label"].isin(statuses)]

if view.empty:
    with st.container(key="card_nomatch"):
        c.render(c.empty_state("history", "No scans match these filters",
                               "Clear the search or pick another health status."))
    st.stop()

total = len(view)
healthy = int((view["tone"] == "good").sum())
problems = view[view["tone"] != "good"]
if problems.empty:
    top_issue, top_sub = "None found", "No scan showed a problem"
else:
    top_counts = problems["finding"].value_counts()
    top_issue = top_counts.index[0]
    top_sub = f"{top_counts.iloc[0]} of {len(problems)} scans with a problem"
c.render(
    '<div class="sf-stats sf-rise" style="--d:60ms">'
    + c.stat("Scans", f"{total:,}", sub=f"of {len(frame):,} in total", icon_name="scan")
    + c.stat("Healthy leaves", f"{healthy / total * 100:.0f}", "%", f"{healthy} of {total} scans", "check")
    + c.stat("Most frequent problem", top_issue, sub=top_sub, icon_name="microscope", text=True)
    + c.stat("Average confidence", fmt_num(view["confidence"].mean(), 1), "%", "How sure the model was", "target")
    + "</div>"
)
st.space("small")

left, right = st.columns([1.5, 1], gap="medium")
with left:
    with st.container(key="card_findings"):
        counts = view["finding"].value_counts()
        if len(counts) > 8:
            counts = pd.concat([counts.iloc[:7], pd.Series({"Other findings": counts.iloc[7:].sum()})])
        bars = counts.rename_axis("finding").reset_index(name="scans")
        c.render(c.section("What the model found", "Scans per finding, most frequent first.", "microscope"))
        st.altair_chart(charts.ranked_bars(bars, "finding", "scans", "Scans"), theme=None, width="stretch")
with right:
    with st.container(key="card_split"):
        c.render(c.section("Health split", "Share of scans in each health status.", "leaf"))
        parts = []
        legend = []
        for status, tone in (("Healthy", "good"), ("Needs attention", "warn"), ("Unhealthy", "crit")):
            count = int((view["status_label"] == status).sum())
            if count == 0:
                continue
            share = count / total * 100
            label = f"{share:.0f}%" if share >= 12 else ""
            parts.append(f'<div class="{tone}" style="flex:{count}" title="{esc(status)}: {count} scans ({share:.0f}%)">{label}</div>')
            legend.append(f'<div class="sf-zone"><div class="sf-zone-name">'
                          f'<span class="sf-zone-sw" style="background:var(--sf-{tone})"></span>{esc(status)}</div>'
                          f'<div class="sf-alt-val">{count} · {share:.0f}%</div></div>')
        c.render('<div class="sf-seg" role="img" aria-label="Health split of scans">' + "".join(parts) + "</div>"
                 + "".join(legend))

st.space("small")
with st.container(key="card_table"):
    c.render(c.section("All scans", f"{total:,} scans, newest first.", "history"))
    table = view.sort_values("id", ascending=False)[
        ["when", "crop", "condition", "status_label", "confidence", "filename"]
    ].rename(columns={"when": "Scanned", "crop": "Crop", "condition": "Condition",
                      "status_label": "Health", "confidence": "Confidence", "filename": "Photo"})
    colours = {"Healthy": "#1E5E35", "Needs attention": "#6B4700", "Unhealthy": "#8E2219"}
    styled = table.style.map(lambda v: f"color: {colours.get(v, '#102A1E')}; font-weight: 600", subset=["Health"])
    st.dataframe(
        styled, hide_index=True, width="stretch", height=min(42 + 36 * len(table), 520),
        column_config={
            "Scanned": st.column_config.DatetimeColumn("Scanned", format="D MMM YYYY, h:mm a"),
            "Confidence": st.column_config.ProgressColumn("Confidence", format="%.1f%%",
                                                          min_value=0, max_value=100, color="#1B7A72"),
            "Photo": st.column_config.TextColumn("Photo file"),
        },
    )
