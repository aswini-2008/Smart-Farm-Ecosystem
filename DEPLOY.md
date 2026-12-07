# Deploying Smart Farm Ecosystem

The code lives in **your GitHub repo**. The recommended free host is
**Streamlit Community Cloud**, which runs the dashboard and the model together
in a single process straight from that repo.

```
GitHub repo (code + model)  ──deploy──▶  Streamlit Community Cloud (live site)
```

## How the app runs in one process

Normally the project runs as two processes: the FastAPI backend
(`uvicorn backend.main:app`) and the Streamlit dashboard
(`streamlit run dashboard/app.py`). Streamlit Community Cloud can only run one
command, so the dashboard also knows how to run the backend logic **in-process**.

`dashboard/farm_core.py` decides this automatically:

1. If a backend is running on `http://127.0.0.1:8000` (the laptop setup), the
   dashboard calls it over HTTP, exactly as before.
2. If no backend is reachable (a host like Streamlit Cloud), it runs the same
   backend logic inside the Streamlit process.

So **nothing changes for local development** — your friend keeps running
`uvicorn` + `streamlit` and it still uses the HTTP backend. Deployment just
works with no configuration.

You can force a mode if you ever need to:

- `SMART_FARM_INPROCESS=1` — always run in-process (no separate backend).
- `SMART_FARM_API_URL=https://my-backend` — always call that backend over HTTP.

---

## Deploy to Streamlit Community Cloud (recommended, free)

1. Go to <https://share.streamlit.io> and sign in with GitHub.
2. Authorize Streamlit to read your repositories.
3. Click **Create app → Deploy a public app from GitHub** and fill in:
   - **Repository:** `cometstriker05-blip/Smart-Farm-Ecosystem`
   - **Branch:** `main`
   - **Main file path:** `dashboard/app.py`
4. Open **Advanced settings** and set **Python version** to **3.13** (the
   version the model was trained and tested with).
5. Click **Deploy**.

The first build takes several minutes because it installs TensorFlow. When it
finishes, your dashboard is live at a `https://<something>.streamlit.app` URL
that you can share.

### Updating the live site later

Push changes to GitHub's `main` branch. Streamlit Community Cloud redeploys
automatically. (Or use **Manage app → Reboot** to force it.)

### Good to know

- **Diagnosis history resets** on redeploy. The SQLite database lives in the
  app's temporary filesystem, which is wiped when the app restarts.
- **The first prediction after a cold start is slow** while TensorFlow loads
  the model. Later predictions are fast.
- **If the build runs out of memory or is too heavy**, change
  `tensorflow==2.21.0` to `tensorflow-cpu==2.21.0` in `requirements.txt` (the
  CPU build is much smaller and the app only does CPU inference). It installs
  the same `tensorflow` module, so local development is unaffected.
- **If it still won't fit the free tier**, see the alternatives below.

---

## Alternative hosts

### Hugging Face Spaces (Docker)

Files for this live in `deploy/huggingface/` (`Dockerfile`, `start.sh`,
`README.md`). The Dockerfile clones this GitHub repo at build time and runs the
FastAPI API + Streamlit UI together on port 7860.

> **Note (2026):** Hugging Face now meters the previously-free CPU Basic tier.
> New free accounts can hit a `cpu-basic quota limit` (403) immediately, which
> effectively requires a **PRO** subscription to run a Docker Space. If you have
> PRO, this path runs the project with zero code changes.

### Render / Railway / Fly.io

These can run the `deploy/huggingface/Dockerfile` (or the app directly). Free
tiers exist but RAM is often tight for TensorFlow and free instances sleep when
idle. Set `SMART_FARM_INPROCESS=1` so one web process serves everything.

---

## Local development (unchanged)

```bash
# Terminal 1 - backend API
uvicorn backend.main:app

# Terminal 2 - dashboard (auto-detects the backend above and uses it)
streamlit run dashboard/app.py
```

To run the whole thing as a single process locally (no separate backend):

```bash
SMART_FARM_INPROCESS=1 streamlit run dashboard/app.py
```
