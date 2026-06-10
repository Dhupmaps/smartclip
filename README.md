🎬 SmartClip:
SmartClip is an intelligent video processing tool that automatically identifies viral-worthy moments from YouTube videos and converts them into vertical (9:16) clips suitable for TikTok, YouTube Shorts, and Instagram Reels.

It combines AI-powered transcript analysis (using OpenAI GPT-4o) with YouTube's "Most Replayed" heatmap data to pinpoint the most engaging segments of a video.

✨ Features
📥 Seamless Downloading: Automatically downloads high-quality video and audio from YouTube.
🧠 AI Analysis: Uses GPT-4o to analyze video transcripts for humor, high energy, and viral potential.
🔥 Heatmap Integration: Leverages YouTube's native heatmap data to find parts that users re-watch the most.
✂️ Smart Editing: Automatically crops landscape videos to vertical (9:16) format, keeping the subject in focus.
🚀 Modern UI: Clean and responsive frontend built with React and Vite.
🛠️ Tech Stack
Backend
Python 3.8+
FastAPI: High-performance API framework.
yt-dlp: Robust YouTube video downloader.
MoviePy: For programmatic video editing and processing.
OpenAI API: For intelligent content analysis.
Frontend
React: UI library.
Vite: Next-generation frontend tooling.
Lucide React: Beautiful & consistent icons.
🚀 Getting Started
Prerequisites
Python 3.8 or higher installed.
Node.js and npm installed.
An OpenAI API Key.
FFmpeg installed and added to your system PATH (required for MoviePy).
1️⃣ Backend Setup
Navigate to the backend directory:
bash
cd backend
Create a virtual environment (optional but recommended):
bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
Install dependencies:
bash
pip install -r requirements.txt
Configure Environment Variables:
Create a .env file in the backend folder.
Add your OpenAI API key:
env
OPENAI_API_KEY=your_sk_key_here
Start the Server:
bash
uvicorn main:app --reload
The backend will run at http://localhost:8000.
2️⃣ Frontend Setup
Navigate to the frontend directory:
bash
cd ../frontend
Install dependencies:
bash
npm install
Start the Development Server:
bash
npm run dev
The frontend will typically run at http://localhost:5173.
📖 Usage
Open the frontend application in your browser.
Paste a YouTube URL into the input field.
Click "Generate Clip".
Wait for the process to complete:
Downloading: Fetches video/audio.
Analyzing: AI and Heatmap logic determines the best segment.
Editing: Crops and formats the video.
Watch and download your new viral clip!
📂 Project Structure
Youtube Scraper/
├── backend/
│   ├── main.py          # FastAPI entry point
│   ├── agent.py         # AI & Heatmap analysis logic
│   ├── downloader.py    # yt-dlp wrapper functions
│   ├── editor.py        # MoviePy editing logic
│   ├── requirements.txt # Python dependencies
│   └── ...
├── frontend/
│   ├── src/             # React source code
│   ├── package.json     # Node dependencies
│   └── ...
└── ...
⚠️ Notes
FFmpeg: Ensure FFmpeg is correctly installed on your system, or MoviePy will fail to process videos.
API Costs: Transcript analysis uses the OpenAI API, which incurs costs based on usage.
