FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    fonts-dejavu-core \
    libcairo2-dev \
    libffi-dev \
    libglib2.0-0 \
    libgl1 \
    libpango1.0-dev \
    libsndfile1 \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install -r requirements.txt

COPY . .
ENTRYPOINT ["python", "reel.py"]
CMD ["--doctor", "--dry-run"]
