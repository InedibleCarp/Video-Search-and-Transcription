import os
import torch
from sentence_transformers import SentenceTransformer, util
from PIL import Image

# 1. Load the CLIP Model (Downloads ~500MB on first run)
# 'clip-ViT-B-32' is the standard, balanced model
MODEL_NAME = "clip-ViT-B-32"
print(f"Loading Search Model: {MODEL_NAME}...")
model = SentenceTransformer(MODEL_NAME)

def index_video_frames(video_id: str, frames_folder: str):
    """
    Reads all .jpg frames in the folder, converts them to vectors,
    and saves them to a local .pt (PyTorch) file.
    """
    if not os.path.exists(frames_folder):
        print("Frames folder not found.")
        return None

    # Get all image files sorted by timestamp (frame_0000_0s.jpg)
    image_files = sorted([f for f in os.listdir(frames_folder) if f.endswith(".jpg")])
    
    if not image_files:
        print("No images found to index.")
        return None

    print(f"Indexing {len(image_files)} frames for {video_id}...")

    # Load images using Pillow
    images = [Image.open(os.path.join(frames_folder, img)) for img in image_files]

    # GENIUS PART: Model converts Images -> Vectors
    embeddings = model.encode(images, convert_to_tensor=True)

    # Save vectors + metadata to disk
    # We store the filename so we can parse the timestamp later
    data = {
        "video_id": video_id,
        "filenames": image_files,
        "embeddings": embeddings
    }
    
    save_path = f"uploads/{video_id}_vectors.pt"
    torch.save(data, save_path)
    print(f"Saved index to {save_path}")
    return save_path

def search_video(video_id: str, query_text: str, top_k: int = 3):
    """
    1. Converts query_text to a vector.
    2. Loads the video's image vectors.
    3. Finds the best matches (Cosine Similarity).
    """
    vector_path = f"uploads/{video_id}_vectors.pt"
    if not os.path.exists(vector_path):
        return {"error": "Video not indexed. Run /process-visual first."}

    # Load saved vectors
    data = torch.load(vector_path)
    image_embeddings = data["embeddings"]
    filenames = data["filenames"]

    # GENIUS PART: Model converts Text -> Vector
    query_embedding = model.encode(query_text, convert_to_tensor=True)

    # MATH PART: Compare Text Vector vs. All Image Vectors
    # util.cos_sim returns a score between 0 (no match) and 1 (perfect match)
    results = util.cos_sim(query_embedding, image_embeddings)[0]

    # Find the top K matches
    # torch.topk returns the scores and the indices (positions) of the best matches
    top_results = torch.topk(results, k=min(top_k, len(filenames)))

    matches = []
    for score, idx in zip(top_results.values, top_results.indices):
        # Parse timestamp from filename "frame_0012_60s.jpg" -> "60s"
        fname = filenames[idx]
        timestamp = int(fname.split("_")[-1].replace("s.jpg", ""))
        
        matches.append({
            "timestamp": timestamp,
            "score": float(score),  # e.g., 0.25 (25% confidence)
            "frame": fname
        })

    return matches