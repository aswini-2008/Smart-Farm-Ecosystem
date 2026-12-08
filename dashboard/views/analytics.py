"""Sensor analytics: every reading charted against the crop's limits, plus the log.

Keeps the original page's content - soil moisture, temperature and humidity
history graphs and the complete sensor records - with a richer presentation.
"""

import streamlit as st

import farm_core
from ui import charts
from ui import components as c
from ui import state
from ui.labels import ALERTS, CROP_NAMES, METRICS, fmt_metric, fmt_num

RULES = farm_core.rules()

c.render(c.page_header(
    "Field intelligence", "activity", "Sensor analytics",
    "Every reading from the field station, charted against your crop's limits, "
    "with the complete sensor log below.",
))

controls, status = st.columns([2, 1], vertical_alignment="bottom")
with controls:
    limit = st.segmented_control("Show the last", [25, 50, 100, 250], default=100, required=True,
                                 format_func=lambda n: f"{n} readings", key="analytics_range")
with status:
    live_html = (c.live_chip(True, "") if state.live()
                 else c.chip("A new reading is logged on each visit", "neutral", "clock"))
    c.render(f'<div style="display:flex;justify-content:flex-end">{live_html}</div>')


def stat_tile(frame, key):
    meta = METRICS[key]
    values = frame[key].dropna()
    latest = values.iloc[-1]
    if len(values) >= 2:
        delta = latest - values.iloc[-2]
        change = ("No change since the last reading" if round(delta, meta["decimals"]) == 0 else
                  f"{'▲' if delta > 0 else '▼'} {fmt_num(abs(delta), meta['decimals'])} since the last reading")
    else:
        change = "First reading"
    return c.stat(meta["label"], fmt_metric(key, latest), meta["unit"],
                  f"{change} · range {fmt_metric(key, values.min())}–{fmt_metric(key, values.max())}",
                  meta["icon"])


@st.fragment(run_every=state.live_every(), key="analytics_live")
def analytics(limit):
    crop = state.crop()
    name = CROP_NAMES.get(crop, crop)
    profile = RULES["crops"][crop]
    try:
        state.take_reading()  # each view logs a reading, as the original page did
        frame = state.history_frame(limit)
    except farm_core.BackendError as exc:
        c.render(c.error_card("Can't load sensor history", str(exc)))
        return
    if frame.empty:
        c.render(c.empty_state("activity", "No readings yet",
                               "Open the Dashboard or turn on the live sensor feed to start logging readings."))
        return

    c.render('<div class="sf-stats">' + "".join(stat_tile(frame, k) for k in METRICS) + "</div>")
    st.space("small")

    panels = [
        ("soil_moisture", "Soil moisture history",
         f"Shaded band: ideal range for {name.lower()}.",
         dict(band=(profile["moisture_low"], profile["moisture_high"],
                    f"Ideal for {name.lower()} {profile['moisture_low']}–{profile['moisture_high']}%"),
              y_domain=(0, 100))),
        ("temperature", "Temperature history",
         f"Dashed line: heat-stress limit for {name.lower()}.",
         dict(rules=[(profile["heat_max"], f"Heat stress above {profile['heat_max']}°C", charts.CRIT)])),
        ("humidity", "Humidity history",
         "Dashed line: above this, with mild temperatures, fungal disease is more likely.",
         dict(rules=[(RULES["disease_humidity"], f"Disease-friendly above {RULES['disease_humidity']}%",
                      charts.WARN)], y_domain=(0, 100))),
        ("rain_forecast_mm", "Rain forecast history",
         "Forecast rain for the next 24 hours at each reading.",
         dict(kind="lollipop", decimals=0,
              rules=[(RULES["rain_delay_mm"], f"{RULES['rain_delay_mm']} mm+: hold irrigation of dry soil", charts.INK_2),
                     (RULES["flood_rain_mm"], f"{RULES['flood_rain_mm']} mm+: heavy rain", charts.WARN)])),
    ]
    for key, title, subtitle, options in panels:
        meta = METRICS[key]
        with st.container(key=f"card_chart_{key}"):
            latest = c.chip(f"Latest {fmt_metric(key, frame[key].iloc[-1])} {meta['unit']}", "info", meta["icon"])
            c.render(c.section(title, subtitle, meta["icon"], right=latest))
            st.altair_chart(
                charts.trend(frame, key, meta["label"], meta["unit"], **options),
                theme=None, width="stretch",
            )

    log = frame.sort_values("ts", ascending=False).copy()
    log["alerts"] = log["alerts"].map(lambda codes: [ALERTS.get(a, {"title": a})["title"] for a in codes]
                                      if isinstance(codes, list) else [])
    log["crop"] = log["crop"].map(lambda k: CROP_NAMES.get(k, str(k).title()))
    with st.container(key="card_log"):
        head, button = st.columns([3, 1], vertical_alignment="center")
        with head:
            c.render(c.section("Complete sensor records", f"{len(log):,} readings, newest first.", "list_checks"))
        with button:
            with st.container(horizontal_alignment="right"):
                export = log.assign(alerts=log["alerts"].map(lambda a: "; ".join(a)))
                export["ts"] = export["ts"].map(lambda t: t.isoformat())
                st.download_button("Download CSV", export.to_csv(index=False).encode("utf-8"),
                                   file_name="smartfarm-sensor-log.csv", mime="text/csv",
                                   icon=":material/download:", key="log_csv")
        st.dataframe(
            log[["ts", "crop", "soil_moisture", "temperature", "humidity", "rain_forecast_mm", "alerts"]],
            hide_index=True, width="stretch", height=min(42 + 36 * len(log), 460),
            column_config={
                "ts": st.column_config.DatetimeColumn("Time", format="D MMM, h:mm:ss a"),
                "crop": st.column_config.TextColumn("Crop"),
                "soil_moisture": st.column_config.NumberColumn("Soil moisture", format="%.1f %%"),
                "temperature": st.column_config.NumberColumn("Temperature", format="%.1f °C"),
                "humidity": st.column_config.NumberColumn("Humidity", format="%.1f %%"),
                "rain_forecast_mm": st.column_config.NumberColumn("Rain forecast", format="%d mm"),
                "alerts": st.column_config.ListColumn("Alerts"),
            },
        )


analytics(limit)
