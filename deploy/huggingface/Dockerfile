# Hugging Face Space (Docker SDK) for the Smart Farm Ecosystem.
# One container runs the FastAPI model API and the Streamlit UI together.
#
# This file goes at the ROOT of your Hugging Face Space repo.
# The project code and trained model are pulled from your GitHub repo at build
# time, so you keep editing code on GitHub and rebuild the Space to redeploy.
FROM python:3.13-slim

# git: to clone the project.  libgomp1: required by TensorFlow at runtime.
RUN apt-get update && apt-get install -y --no-install-recommends \
        git libgomp1 && \
    rm -rf /var/lib/apt/lists/*

# Hugging Face runs the container as uid 1000.
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH
WORKDIR /home/user/app

# Your GitHub repo (code + model). Already set to your repo; override at build
# only if you rename or move it.
ARG REPO_URL=https://github.com/cometstriker05-blip/Smart-Farm-Ecosystem
ARG REPO_REF=main
RUN git clone --depth 1 --branch "$REPO_REF" "$REPO_URL" .

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

ENV SMART_FARM_API_URL=http://127.0.0.1:8000 \
    FARM_DB_PATH=/home/user/app/farm.db \
    TF_CPP_MIN_LOG_LEVEL=3

# Streamlit serves the UI on 7860, Hugging Face's default public port.
EXPOSE 7860
CMD ["bash", "deploy/huggingface/start.sh"]
