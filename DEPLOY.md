# Deploying Smart Farm Ecosystem

The code lives in **your GitHub repo**. The live site runs on a **Hugging Face
Space** (Docker), which builds from that repo. The Space runs the FastAPI model
API and the Streamlit dashboard together in one container.

```
GitHub repo (code + model)  ──clone at build──▶  Hugging Face Space (live site)
```

## 1. Put the code on GitHub

1. Create a new, empty repository on GitHub (no README, no .gitignore).
2. Send the repo URL; the remote is set and the project is pushed to it.

## 2. Create the Hugging Face Space

1. Make a free account at <https://huggingface.co>.
2. Go to **New → Space**. Choose:
   - **Space SDK:** Docker → **Blank**
   - **Space hardware:** CPU basic (free) is enough.
3. Create the Space. It starts empty.

## 3. Add the deploy files to the Space

Copy two files from this repo's `deploy/huggingface/` folder into the **root of
the Space repo**:

- `Dockerfile` — already points at your repo
  (`cometstriker05-blip/Smart-Farm-Ecosystem`); no edit needed.
- `README.md` — the Space description and settings.

Also copy `deploy/huggingface/start.sh` — or leave it; the Dockerfile clones it
from your GitHub repo at build time, so it only needs to exist on GitHub.

You can add these through the Space's **Files → Add file** page in the browser,
or by pushing to the Space's git remote.

## 4. The Space builds and goes live

Hugging Face builds the image and starts it. First build takes a few minutes
(installing TensorFlow). When it finishes, the dashboard is live at
`https://huggingface.co/spaces/<you>/<space-name>`.

## Updating the live site later

1. Push code changes to GitHub.
2. In the Space, open **Settings → Factory rebuild**. It re-clones GitHub and
   redeploys.

## Good to know

- **Diagnosis history resets** on each rebuild. The SQLite database lives inside
  the container, which is wiped on rebuild. Add Hugging Face **persistent
  storage**, or a hosted database, if the history must survive rebuilds.
- **First prediction after a cold start** is slower while the model loads.
- **requirements.txt** is pinned to the versions the model was trained with. If
  the Hugging Face build can't find a matching TensorFlow wheel for Linux,
  loosen `tensorflow==2.21.0` to `tensorflow` and rebuild.
