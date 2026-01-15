import yt_dlp
import os
import uuid

import glob

def get_video_metadata(url: str):
    """
    Fetches metadata and subtitles/transcript WITHOUT downloading the video.
    Returns dict with 'title', 'duration', and 'transcript' (if available).
    """
    # Use a specific temp filename pattern to easily find the sub file
    temp_id = str(uuid.uuid4())
    temp_template = f"temp_subs/{temp_id}"
    
    # Get robust FFMPEG path
    import imageio_ffmpeg
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

    ydl_opts = {
        'ffmpeg_location': ffmpeg_path, # Ensure we use the working binary
        'skip_download': True,
        'writesubtitles': True,
        'writeautomaticsub': True,
        'ignoreerrors': True,
        'subtitleslangs': ['en'],
        'subtitlesformat': 'vtt',
        'outtmpl': temp_template,  # Save with unique ID
        'quiet': True,
        'extractor_args': {'youtube': {'player_client': ['ios', 'web']}},
        # MASQUERADE AS BROWSER TO AVOID 403 / "Sign in"
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-us,en;q=0.5',
        }
    }

    transcript_text = ""
    os.makedirs("temp_subs", exist_ok=True)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        
        if info is None:
             raise Exception("Video unavailable (yt-dlp blocked or invalid URL).")
             
        # yt-dlp doesn't return the subtitle content directly in info dict when skip_download is True
        # It writes a file like "temp_subs/{uuid}.en.vtt"
        
        # Find the file
        vtt_files = glob.glob(f"{temp_template}*.vtt")
        if vtt_files:
            with open(vtt_files[0], 'r', encoding='utf-8') as f:
                transcript_text = f.read()
            
            # Clean up
            os.remove(vtt_files[0])
            
    # Add transcript and analytics to info object
    info['transcript'] = transcript_text
    info['heatmap'] = info.get('heatmap') # List of {start_time, end_time, value}
    info['chapters'] = info.get('chapters') # List of {start_time, end_time, title}
    return info

def download_video_section(url: str, start_time: int, end_time: int, output_path: str):
    """
    Downloads the FULL video (fallback strategy) to ensure Robustness.
    We will cut it in the editor step.
    """
    ydl_opts = {
        'format': 'best[ext=mp4]', # Use single file to avoid needing ffmpeg for merge
        'outtmpl': output_path,
        'quiet': False,
        'extractor_args': {'youtube': {'player_client': ['ios', 'web']}},
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        }
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    
    return output_path
