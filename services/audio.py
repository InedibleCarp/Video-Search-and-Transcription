import whisper
import torch
import os

# Global model variable to load only once
MODEL_SIZE = "base"
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Loading Whisper model ({MODEL_SIZE}) on {device}...")
model = whisper.load_model(MODEL_SIZE, device=device)

def transcribe_file(file_path: str, video_id: str):
    """
    Runs Whisper transcription on a specific file.
    """
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return None

    print(f"Starting transcription for {video_id}...")
    
    # Run transcription
    # specific fp16=False setting helps avoid some CPU warnings
    result = model.transcribe(file_path, fp16=False)
    
    # Save transcript to disk (simple storage for now)
    output_path = f"uploads/{video_id}_transcript.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(result["text"])
        
    print(f"Finished transcription for {video_id}. Saved to {output_path}")
    return result