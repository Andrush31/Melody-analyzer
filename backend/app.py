from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import shutil
import tempfile

from services.downloader import download_audio
from services.chord_extractor import extract_chords
from services.lyric_extractor import extract_lyrics
from services.stem_separator import separate_stems

# Dedicated folder to store and serve the audio stems
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static_audio")
os.makedirs(STATIC_DIR, exist_ok=True)

app = FastAPI(title="Guitar Chord Extractor")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For dev, allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExtractRequest(BaseModel):
    url: str

@app.post("/api/extract")
def extract(request: ExtractRequest):
    try:
        print(f"Starting extraction for URL: {request.url}", flush=True)
        # Download audio
        tmp_dir = tempfile.gettempdir()
        print(f"Downloading to temp dir: {tmp_dir} ...", flush=True)
        audio_path = download_audio(request.url, tmp_dir)
        print(f"Download finished: {audio_path}", flush=True)
        
        # 1. STEM SEPARATION
        # Demucs will process the audio to extract the 4 stems
        stems, track_name = separate_stems(audio_path, output_dir=STATIC_DIR)
        
        # 2. EXTRACT CHORDS from 'other' track (guitar/keys)
        print("Extracting chords from instrumental track...", flush=True)
        chords = extract_chords(stems["other"])
        print("Chords extracted successfully!", flush=True)
        
        # 3. EXTRACT LYRICS from 'vocals' track
        print("Extracting lyrics from isolated vocals...", flush=True)
        lyrics = extract_lyrics(stems["vocals"])
        print("Lyrics extracted successfully!", flush=True)
        
        # Align lyrics with chords
        print("Aligning lyrics with chords...", flush=True)
        blocks = []
        used_chords_set = {c["chord"] for c in chords}
        
        chords.sort(key=lambda x: x["raw_time"])
        lyrics.sort(key=lambda x: x["start"]) # lyrics is now segments
        
        chord_q = chords.copy()
        
        for seg in lyrics:
            # Pop all chords that happen before this vocal segment starts (buffer 1.5s)
            instrumental_chords = []
            while chord_q and chord_q[0]["raw_time"] < (seg["start"] - 1.5):
                instrumental_chords.append(chord_q.pop(0))
            
            if instrumental_chords:
                blocks.append({
                    "type": "instrumental", 
                    "chords": [{"chord": c["chord"], "time": c["time"]} for c in instrumental_chords]
                })
                
            # Pop all chords that happen DURING this vocal segment
            segment_chords = []
            while chord_q and chord_q[0]["raw_time"] <= seg["end"] + 1.0:
                segment_chords.append(chord_q.pop(0))
                
            # Ensure every word has a chords_list
            for w in seg["words"]:
                w["chords_list"] = []
                
            # Map each chord to the closest word in time
            for sc in segment_chords:
                best_word = min(seg["words"], key=lambda w: abs(w["start"] - sc["raw_time"]))
                if not any(existing == sc["chord"] for existing in best_word["chords_list"]):
                    best_word["chords_list"].append(sc["chord"])
                    
            blocks.append({
                "type": "verse",
                "text": seg["text"],
                "words": seg["words"]
            })
            
        # Any remaining chords are an instrumental outro
        if chord_q:
            blocks.append({
                "type": "instrumental", 
                "chords": [{"chord": c["chord"], "time": c["time"]} for c in chord_q]
            })
            
        final_payload = {
            "used_chords": sorted(list(used_chords_set)),
            "blocks": blocks,
            "stems": {
                "vocals": f"http://localhost:8000/static/htdemucs/{track_name}/vocals.mp3",
                "drums": f"http://localhost:8000/static/htdemucs/{track_name}/drums.mp3",
                "bass": f"http://localhost:8000/static/htdemucs/{track_name}/bass.mp3",
                "other": f"http://localhost:8000/static/htdemucs/{track_name}/other.mp3"
            }
        }

        # We can clean up the original mixed temp file since stems exist
        if os.path.exists(audio_path):
            os.remove(audio_path)
            
        return {"success": True, "data": final_payload}
        
    except Exception as e:
        print(f"Error extracting chords: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
