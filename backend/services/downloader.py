import yt_dlp
import os
import uuid
import tempfile

def download_audio(youtube_url: str, output_dir: str = None) -> str:
    if output_dir is None:
        output_dir = tempfile.gettempdir()
    """
    Downloads audio from a YouTube URL and returns the path to the downloaded file.
    """
    job_id = str(uuid.uuid4())
    output_path = os.path.join(output_dir, f"{job_id}.%(ext)s")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': output_path,
        'noplaylist': True,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
            'preferredquality': '192',
        }],
        'quiet': False,
        'no_warnings': False,
    }
    
    # Run download
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([youtube_url])
        
    final_output = os.path.join(output_dir, f"{job_id}.wav")
    return final_output
