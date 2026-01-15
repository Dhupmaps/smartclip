from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import uuid
from downloader import get_video_metadata, download_video_section
from agent import analyze_transcript
from editor import resize_to_vertical

from fastapi.staticfiles import StaticFiles

app = FastAPI(title="SmartClip API")
os.makedirs("processed", exist_ok=True)
app.mount("/static", StaticFiles(directory="processed"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    url: str

@app.post("/process-video")
def process_video(request: VideoRequest):
    try:
        # 1. Get Metadata & Transcript
        print(f"Processing URL: {request.url}")
        info = get_video_metadata(request.url)
        
        # Extract transcript text
        transcript_text = info.get('transcript', '')
        
        if not transcript_text:
            print("No transcript found. Defaulting...")

        # 2. Analyze with Agent
        print("Analyzing transcript & heatmap...")
        
        # Pass heatmap and duration
        viral_result = analyze_transcript(
            transcript_text, 
            heatmap=info.get('heatmap'), 
            chapters=info.get('chapters'),
            duration=info.get('duration')
        )
        print(f"Viral Analysis: {viral_result}")
        
        start = 0
        end = 60
        segments = []

        if viral_result.get('type') == 'multi_segment':
            segments = viral_result.get('segments', [])
            # For downloading, we download the WHOLE video anyway, so we don't need a single start/end for downloader
            # downloader.py already downloads full video
        else:
            start = viral_result.get("start_time", 0)
            end = viral_result.get("end_time", 60)
        
        # 3. Download Video
        print(f"Downloading video... (Will extract segments: {segments if segments else f'{start}-{end}'})")
        output_filename = f"downloads/{uuid.uuid4()}.mp4"
        os.makedirs("downloads", exist_ok=True)
        # We download the FULL video always now
        download_video_section(request.url, 0, 0, output_filename)
        
        # 4. Edit Video
        print("Editing video...")
        processed_filename = f"processed/{uuid.uuid4()}.mp4"
        os.makedirs("processed", exist_ok=True)
        
        resize_to_vertical(
            output_filename, 
            processed_filename, 
            start_time=start, 
            end_time=end, 
            segments=segments
        )
        
        # Return the RELATIVE path so frontend can serve it
        return {
            "status": "completed", 
            "videoUrl": f"/static/{os.path.basename(processed_filename)}",
            "title": info.get('title', 'Viral Clip'),
            "clip_info": viral_result
        }

    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        print(f"Error: {e}")
        print("FULL TRACEBACK:")
        print(error_msg)
        with open("last_error.log", "w") as f:
            f.write(error_msg)
        raise HTTPException(status_code=500, detail=str(e))
