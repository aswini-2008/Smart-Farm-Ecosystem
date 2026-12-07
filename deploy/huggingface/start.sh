#!/usr/bin/env bash
set -euo pipefail

# Start the model API (loads TensorFlow) on localhost.
uvicorn backend.main:app --host 127.0.0.1 --port 8000 &

# Wait until the API answers before launching the UI, so the first page load
# doesn't fail while the model is still loading.
echo "Waiting for the model API to start..."
until python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/')" >/dev/null 2>&1; do
  sleep 1
done
echo "Model API is up. Starting the dashboard."

# Streamlit UI on the public port.
exec streamlit run dashboard/app.py \
  --server.port 7860 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --browser.gatherUsageStats false
