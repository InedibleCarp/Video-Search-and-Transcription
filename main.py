import shutil
import os
import uuid
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from services.audio import transcribe_file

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