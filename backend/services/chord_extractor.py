import librosa
import numpy as np
import scipy.signal

NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
CHORD_TYPES = ['', 'm', '7', 'maj7', 'm7', 'sus2', 'sus4', 'dim']

# Build the 96-chord name list
CHORDS = []
for t in CHORD_TYPES:
    for n in NOTES:
        CHORDS.append(n + t)

def get_chord_templates():
    """
    Generate binary templates for 96 complex chords.
    """
    templates = []
    
    template_definitions = {
        '': [0, 4, 7],         # Major
        'm': [0, 3, 7],        # Minor
        '7': [0, 4, 7, 10],    # Dominant 7th
        'maj7': [0, 4, 7, 11], # Major 7th
        'm7': [0, 3, 7, 10],   # Minor 7th
        'sus2': [0, 2, 7],     # Suspended 2nd
        'sus4': [0, 5, 7],     # Suspended 4th
        'dim': [0, 3, 6]       # Diminished
    }

    # Order must match CHORDS list above.
    for suffix in CHORD_TYPES:
        intervals = template_definitions[suffix]
        for root in range(12):
            t = np.zeros(12)
            for interval in intervals:
                t[(root + interval) % 12] = 1.0
            # Normalize vector to ensure fair cosine similarity between 3-note and 4-note complexes
            t = t / np.linalg.norm(t)
            templates.append(t)
            
    return np.array(templates)

def extract_chords(audio_path: str):
    """
    Extract high-precision chords from an isolated audio track.
    """
    # Load audio (mono because it's already an isolated stem)
    # Increased sample rate to 22050 for CQT accuracy
    y, sr = librosa.load(audio_path, sr=22050, mono=True, duration=180)
    
    # 1. ESTIMATE TUNING
    print("Estimating track tuning deviation...")
    tuning = librosa.estimate_tuning(y=y, sr=sr)
    print(f"Correction offset: {tuning:.2f} semitones.")
    
    # 2. COMPUTE HIGH-RES CHROMAGRAM (CQT)
    # CQT is far superior for isolating precise harmonics over STFT
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, tuning=tuning, bins_per_octave=36)
    
    # Smooth the chroma over time to avoid jumping chords every fraction of a second
    # kernel (1, 31) -> ~0.7 seconds of smoothing at 22050Hz/512 hop
    chroma = scipy.signal.medfilt2d(chroma, kernel_size=(1, 31))
    
    # 3. ADVANCED TEMPLATE MATCHING
    templates = get_chord_templates()
    
    results = []
    hop_length = 512
    frames_per_sec = sr / hop_length
    chunk_size = int(frames_per_sec)  # process in 1 second chunks for stability
    num_chunks = chroma.shape[1] // chunk_size
    
    raw_chord_idx = []
    
    for i in range(num_chunks):
        start_frame = i * chunk_size
        end_frame = start_frame + chunk_size
        
        # Mean chroma vector for this chunk
        mean_chroma = np.mean(chroma[:, start_frame:end_frame], axis=1)
        mean_chroma = mean_chroma / (np.linalg.norm(mean_chroma) + 1e-6)
        
        # Match with templates via cosine similarity
        similarities = []
        for t in templates:
            sim = np.dot(mean_chroma, t)
            similarities.append(sim)
            
        best_chord_idx = int(np.argmax(similarities))
        raw_chord_idx.append(best_chord_idx)

    if not raw_chord_idx:
        return []

    # 4. DEBOUNCE / POST-PROCESSING
    # Only register a chord change if the new chord is stable for at least 2 consecutive checks
    filtered_chords = []
    if raw_chord_idx:
        current_chord = raw_chord_idx[0]
        filtered_chords.append(current_chord)
        
        for i in range(1, len(raw_chord_idx)):
            if raw_chord_idx[i] != current_chord:
                if i == len(raw_chord_idx) - 1 or raw_chord_idx[i] == raw_chord_idx[i+1]:
                    current_chord = raw_chord_idx[i]
            filtered_chords.append(current_chord)

    # Generate final payload
    for i, chord_idx in enumerate(filtered_chords):
        best_chord = CHORDS[chord_idx]
        time_sec = i
        minutes = time_sec // 60
        seconds = time_sec % 60
        time_str = f"{minutes}:{seconds:02d}"
        
        if not results or results[-1]['chord'] != best_chord:
            results.append({
                "time": time_str,
                "chord": best_chord,
                "raw_time": time_sec
            })
            
    return results
