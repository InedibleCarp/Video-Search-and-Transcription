import shutil
import os
import uuid
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from services.audio import transcribe_file
from services.llm import generate_summary
from services.vision import extract_frames
from services.search import index_video_frames, search_video

app = FastAPI(title="Video AI Engine")

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
def root():
    return {"message": "Video AI Engine is running"}

@app.post("/upload-video/")
async def upload_video(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    1. Uploads a video file.
    2. Generates a unique ID.
    3. Starts transcription in the background.
    """
    
    # Generate unique ID for this video
    video_id = str(uuid.uuid4())
    file_extension = file.filename.split(".")[-1]
    file_path = os.path.join(UPLOAD_DIR, f"{video_id}.{file_extension}")
    
    # Save the file to disk
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save file: {e}")

    # Trigger Background Task (Non-blocking)
    # We pass the function reference and its arguments
    background_tasks.add_task(transcribe_file, file_path, video_id)

    return {
        "message": "Video uploaded successfully. Processing started.",
        "video_id": video_id,
        "filename": file.filename
    }

@app.get("/status/{video_id}")
def get_status(video_id: str):
    """
    Check if the transcript exists yet.
    """
    transcript_path = os.path.join(UPLOAD_DIR, f"{video_id}_transcript.txt")
    
    if os.path.exists(transcript_path):
        with open(transcript_path, "r") as f:
            content = f.read()
        return {"status": "completed", "transcript_preview": content[:200]}
    
    return {"status": "processing (or file not found)"}

@app.post("/summarize/{video_id}")
async def summarize_video(video_id: str):
    """
    1. Reads the local transcript file.
    2. Sends it to OpenAI.
    3. Returns the AI summary.
    """
    transcript_path = os.path.join(UPLOAD_DIR, f"{video_id}_transcript.txt")
    
    # 1. Check if transcript exists
    if not os.path.exists(transcript_path):
        raise HTTPException(status_code=404, detail="Transcript not found. Did you upload the video first?")
    
    # 2. Read the transcript
    with open(transcript_path, "r", encoding="utf-8") as f:
        transcript_text = f.read()
        
    # 3. Generate Summary
    # Note: For very long videos, this might take 5-10 seconds, so we await it here.
    # In a real app, you might want to background task this too, but it's fast enough for now.
    summary = generate_summary(transcript_text)
    
    # 4. Save Summary to disk (Optional, but good for caching)
    summary_path = os.path.join(UPLOAD_DIR, f"{video_id}_summary.md")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(summary)
        
    return {"video_id": video_id, "summary": summary}

@app.post("/process-visual/{video_id}")
async def process_visual(video_id: str, background_tasks: BackgroundTasks):
    """
    Triggers the process of extracting frames from the video and then indexing them.
    """
    
    # 1. Find the video file (we don't know the extension yet)
    video_path = None
    for file in os.listdir(UPLOAD_DIR):
        # Look for the file that starts with the ID but isn't a text/metadata file
        if file.startswith(video_id) and not file.endswith((".txt", ".md", ".pt", ".json")):
             video_path = os.path.join(UPLOAD_DIR, file)
             break
             
    if not video_path or not os.path.exists(video_path):
         raise HTTPException(status_code=404, detail="Video file not found. Did you upload it first?")

    # 2. Define where frames will be saved: uploads/frames/{video_id}/
    frames_output_dir = os.path.join(UPLOAD_DIR, "frames", video_id)

    # 3. Define a wrapper function to do both steps: Extract -> Index
    # This runs in the background so the API returns immediately
    def full_visual_pipeline(vid_path, out_dir, vid_id):
        # Step A: Extract Frames (e.g., every 5 seconds)
        print(f"[{vid_id}] Starting frame extraction...")
        extract_frames(vid_path, out_dir, 5)
        
        # Step B: Index Frames (Convert images to vectors)
        print(f"[{vid_id}] Starting vector indexing...")
        index_video_frames(vid_id, out_dir)
        print(f"[{vid_id}] Visual processing complete.")

    # 4. Add to background tasks
    background_tasks.add_task(full_visual_pipeline, video_path, frames_output_dir, video_id)

    return {"message": "Visual processing (Extraction + Indexing) started.", "video_id": video_id}

@app.get("/search/{video_id}")
def search_in_video(video_id: str, query: str):
    """
    Semantic Search: Finds the timestamp where the 'query' appears visually.
    """
    results = search_video(video_id, query)
    return {"video_id": video_id, "query": query, "matches": results}