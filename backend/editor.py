from moviepy.editor import VideoFileClip, concatenate_videoclips
import os

def resize_to_vertical(input_path: str, output_path: str, start_time: int = 0, end_time: int = None, segments: list = None):
    """
    Cuts the video and crops the center to make it 9:16 vertical.
    Supports single cut (start/end) OR multi-segment (segments list).
    """
    # try: <--- REMOVED
    raw_clip = VideoFileClip(input_path)
    
    final_cut = None

    if segments and len(segments) > 0:
        # Multi-segment mode
        clips = []
        for seg in segments:
            s, e = seg['start_time'], seg['end_time']
            # Clamp
            s = max(0, s)
            e = min(e, raw_clip.duration)
            if s < e:
                clips.append(raw_clip.subclip(s, e))
        
        if clips:
            final_cut = concatenate_videoclips(clips)
    
    if final_cut is None:
        # Single segment fallback
        if end_time:
            # Clamp end_time
            safe_end = min(end_time, raw_clip.duration)
            if safe_end <= start_time:
                 safe_end = raw_clip.duration
                 if start_time >= raw_clip.duration:
                     start_time = 0
            
            final_cut = raw_clip.subclip(start_time, safe_end)
        else:
            final_cut = raw_clip
    
    # Calculate new dimensions
    width, height = final_cut.size
    new_width = int(height * (9/16))
    
    # Ensure width is even (H.264 requirement)
    if new_width % 2 != 0:
        new_width -= 1
    
    # Center crop
    x1 = (width / 2) - (new_width / 2)
    x2 = (width / 2) + (new_width / 2)
    
    cropped_clip = final_cut.crop(x1=x1, y1=0, x2=x2, y2=height)
    
    # Resize to 1080x1920 (optional, but good for standardization)
    # final_clip = cropped_clip.resize((1080, 1920)) 
    
    # Write output
    cropped_clip.write_videofile(
        output_path, 
        codec='libx264', 
        audio_codec='aac', 
        temp_audiofile='temp-audio.m4a', 
        remove_temp=True,
        ffmpeg_params=['-pix_fmt', 'yuv420p']
    )
    
    cropped_clip.close()
    if final_cut:
        final_cut.close()
    raw_clip.close()
    return output_path
    
    # except Exception as e:
    #     print(f"Error processing video: {e}")
    #     return None
