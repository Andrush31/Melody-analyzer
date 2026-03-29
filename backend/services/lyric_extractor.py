import whisper
import os

print("Initializating Whisper 'base' model... (this may take a bit on first run)", flush=True)
model = whisper.load_model("base")
print("Whisper model loaded!", flush=True)

def extract_lyrics(audio_path: str):
    """
    Extracts word-level timestamps from the song using OpenAI Whisper.
    Returns a list of dicts: {"word": str, "start": float, "end": float}
    """
    print(f"Starting Whisper lyric extraction on {audio_path}...", flush=True)
    # word_timestamps=True instructs whisper to align the transcript to individual words
    result = model.transcribe(audio_path, word_timestamps=True)
    
    segments_timeline = []
    
    # Extract the words and build segment lines
    for segment in result.get("segments", []):
        seg_words = []
        for word_info in segment.get("words", []):
            word_text = word_info.get("word", "")  # Keep spaces for layout logic
            if word_text.strip():
                seg_words.append({
                    "word": word_text,
                    "start": word_info.get("start", 0),
                    "end": word_info.get("end", 0),
                    "chords_list": []
                })
        
        if seg_words:
            segments_timeline.append({
                "text": segment.get("text", "").strip(),
                "start": segment.get("start", 0),
                "end": segment.get("end", 0),
                "words": seg_words
            })
            
    print("Lyric transcription complete!", flush=True)
    return segments_timeline
