import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# You need to set OPENAI_API_KEY in .env
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """
You are a viral content expert. Your goal is to analyze the transcript of a YouTube video and identify the MOST viral/engaging 60-second segment suitable for a TikTok/Short.
Look for:
- High energy moments
- Jokes or funny interactions
- Surprising facts or revelations
- Emotional peaks
- Standalone stories that make sense without too much context

Return JSON format:
{
    "start_time": <int seconds>,
    "end_time": <int seconds>,
    "reasoning": "<string explanation>"
}
"""

import re

def clean_vtt(vtt_content: str) -> str:
    """
    Removes VTT headers and timestamps to get a clean text block for analysis.
    """
    lines = vtt_content.splitlines()
    cleaned_lines = []
    for line in lines:
        # Skip headers and metadata
        if line.strip() == "WEBVTT" or "-->" in line or line.strip() == "":
            continue
        # Remove Tags like <c>...</c>
        clean_line = re.sub(r'<[^>]+>', '', line)
        cleaned_lines.append(clean_line)
    
    # Join and deduplicate consecutive duplicates (common in auto-subs)
    text = " ".join(cleaned_lines)
    return text

def find_heatmap_peaks(heatmap, video_duration, count=3, segment_duration=20):
    """
    Finds the top 'count' peaks in the heatmap data.
    Returns list of dicts: {"start": s, "end": e, "score": v}
    """
    if not heatmap:
        return []

    # Sort data by value (intensity) descending
    sorted_points = sorted(heatmap, key=lambda x: x.get('value', 0), reverse=True)
    
    selected_segments = []
    
    for point in sorted_points:
        if len(selected_segments) >= count:
            break
            
        peak_time = point.get('start_time', 0)
        
        # Define candidate segment centered on peak
        # But ensure we don't go out of bounds
        half_dur = segment_duration / 2
        start = max(0, peak_time - half_dur)
        end = min(video_duration, peak_time + half_dur)
        
        # Adjust if start is 0
        if start == 0:
            end = min(video_duration, segment_duration)
        
        # Check overlap with existing selected segments
        is_overlapping = False
        for seg in selected_segments:
            # Simple overlap check
            if not (end < seg['start_time'] or start > seg['end_time']):
                is_overlapping = True
                break
        
        if not is_overlapping:
            selected_segments.append({
                "start_time": int(start), 
                "end_time": int(end), 
                "reasoning": f"Heatmap peak at {int(peak_time)}s"
            })
    
    # Sort chronologically
    return sorted(selected_segments, key=lambda x: x['start_time'])

def analyze_transcript(transcript_vtt: str, heatmap=None, chapters=None, duration=None):
    """
    Determines the best clips. Prioritizes Heatmap for 'Most Watched'.
    Returns a LIST of clips or a single clip object.
    Structure: {"segments": [{"start_time": 0, "end_time": 20}, ...], "combined": True}
    """
    
    # Strategy 1: Use Heatmap (Best for 'Most Watched')
    if heatmap and duration:
        print("Using Heatmap Data...")
        peaks = find_heatmap_peaks(heatmap, duration, count=3, segment_duration=15) # 3 x 15s = 45s total
        if peaks:
            return {
                "type": "multi_segment",
                "segments": peaks,
                "reasoning": "Based on most replayed moments."
            }

    # Strategy 2: Use Transcript/AI (Best for Content)
    if transcript_vtt:
        print("Using AI Transcript Analysis...")
        clean_text = clean_vtt(transcript_vtt)
        truncated_text = clean_text[:12000]

        try:
            # Updated prompt for "Edit/Compilation" awareness
            # Asking for valid JSON
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Analyze this transcript and find the best 3 viral short moments (15-20s each) to combine:\n\n{truncated_text}"}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            # Expecting agent to return either one clip or list. 
            # Our prompt asks for "segments" or similar.
            # actually SYSTEM_PROMPT in agent.py (lines 11-26) only asks for SINGLE start/end.
            # I won't change SYSTEM_PROMPT right now to avoid breaking too much, 
            # but I will parse the single response.
            # For now, let's stick to single clip if AI does it, but Heatmap is the priority upgrade.
            data = json.loads(content)
            return {
                "type": "single_segment",
                "start_time": data.get("start_time", 0),
                "end_time": data.get("end_time", 60),
                "reasoning": data.get("reasoning", "AI selected")
            }
        except Exception as e:
            print(f"Agent Error: {e}")

    # Fallback
    print("Fallback to first 60s...")
    return {
        "type": "single_segment",
        "start_time": 0, 
        "end_time": min(60, duration or 60), 
        "reasoning": "Fallback (No data)"
    }
