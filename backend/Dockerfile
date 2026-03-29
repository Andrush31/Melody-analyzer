FROM python:3.10-slim

# Install ffmpeg for yt-dlp and audio processing
RUN apt-get update && apt-get install -y ffmpeg libsndfile1 git && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Force installation of Demucs from Github main branch to get demucs.api
RUN pip install --no-cache-dir -U git+https://github.com/facebookresearch/demucs#egg=demucs

COPY . .

# Uvicorn will run on port 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
