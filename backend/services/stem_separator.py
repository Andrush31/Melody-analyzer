import os
import torch
import soundfile as sf
import librosa
from demucs.api import Separator

def separate_stems(audio_path: str, output_dir: str):
    """
    Runs Demucs separated stem extraction on a given audio file.
    Returns a dict with paths to the 4 isolated tracks and the track name.
    """
    print(f"Starting Demucs source separation on {audio_path}... (This will take a few minutes!)", flush=True)
    
    track_name = os.path.splitext(os.path.basename(audio_path))[0]
    stem_dir = os.path.join(output_dir, "htdemucs", track_name)
    os.makedirs(stem_dir, exist_ok=True)
    
    # 1. Load audio natively (Demucs models operate best at 44.1kHz stereo)
    print("Loading audio for Demucs...", flush=True)
    y, sr = librosa.load(audio_path, sr=44100, mono=False)
    
    # Convert to PyTorch Tensor shape (channels, samples)
    if y.ndim == 1:
        # Mono to Stereo representation
        y_tensor = torch.tensor(y).unsqueeze(0).expand(2, -1)
    else:
        y_tensor = torch.tensor(y)
        
    print("Running Demucs AI isolated models... please wait.", flush=True)
    
    # 2. Run API logic. We use Demucs internal method instead of the CLI 
    # to completely bypass the 'torchaudio.save / torchcodec' dependency crash. 
    separator = Separator(model="htdemucs")
    
    # separate_tensor returns (original_mix, dict_of_stems)
    _, isolated = separator.separate_tensor(y_tensor)
    
    stems = {}
    
    import subprocess

    print("Saving isolated HD tracks to disk...", flush=True)
    # 3. Save purely via 'soundfile' and compress to MP3 for Web seeking
    for name, track_tensor in isolated.items():
        out_path_wav = os.path.join(stem_dir, f"{name}.wav")
        out_path_mp3 = os.path.join(stem_dir, f"{name}.mp3")
        
        # CPU tensor to numpy, transposed from (channels, samples) to (samples, channels) for SF
        audio_data = track_tensor.cpu().numpy().T
        sf.write(out_path_wav, audio_data, sr)
        
        # Convert WAV to seekable MP3 to fix CORS/Range issues in Chrome
        subprocess.run(["ffmpeg", "-y", "-i", out_path_wav, "-b:a", "128k", out_path_mp3], check=True, capture_output=True)
        os.remove(out_path_wav) # clean large file
        
        stems[name] = out_path_mp3
    
    print(f"Demucs source separation complete! Stems saved in {stem_dir}", flush=True)
    return stems, track_name
