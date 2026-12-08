# SmartFarm dashboard (Streamlit)

```
streamlit run dashboard/app.py
```

With `uvicorn backend.main:app` running, the dashboard uses that API. Without
it (for example on Streamlit Community Cloud), it runs the same backend logic
in-process. See `farm_core.py`.

## Layout

| Path | Purpose |
|---|---|
| `app.py` | Page config, theme, sidebar navigation and farm settings |
| `views/` | One file per page (dashboard, scanner, history, risks, recommendations, analytics) |
| `ui/theme.py` | Global CSS and design tokens |
| `ui/components.py` | HTML building blocks (page header, chips, stat tiles, meters, banners) |
| `ui/charts.py` | Altair charts (sensor trends, ranked bars) |
| `ui/farm_map.py` | The Field Overview farm map |
| `ui/labels.py` | Every user-facing label, unit and status tone |
| `ui/state.py` | Settings, readings, history and time zones |
| `farm_core.py` | Backend access (HTTP or in-process), rules and model warm-up |

`.streamlit/config.toml` (repo root) holds the theme colors and fonts.

## Conventions

- Render custom HTML with `components.render()`. It uses `st.markdown`,
  because `st.html` strips inline SVG (icons, sparklines, the farm map).
- Escape any data that goes into HTML with `labels.esc()`.
- Status colors mean status only (healthy / needs attention / at risk) and
  always come with an icon and a label. Sensor data uses the teal series color.
- Style a group of native widgets as a card with `st.container(key="card_...")`.
- Thresholds drawn on charts come from the rules code via `farm_core.rules()`,
  so the UI never drifts from the logic.
