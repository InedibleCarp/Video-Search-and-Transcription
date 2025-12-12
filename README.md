# Video AI Engine

A multimodal AI backend that transforms raw video into searchable, summarized, and structured data. This system uses **OpenAI Whisper** for transcription, **GPT-4** for summarization, and **CLIP** for semantic visual search.

## 🚀 Features

  * **Feature A: AI Transcription**
      * Converts video audio to text using OpenAI's Whisper model (running locally).
      * Generates accurate transcripts with timestamps.
  * **Feature B: Smart Summarization**
      * Uses LLMs (GPT-4o) to generate a concise abstract and key bullet points from the transcript.
  * **Feature C: Semantic Video Search**
      * "Search by meaning, not just keywords."
      * Indexes visual frames using CLIP vectors.
      * Allows users to search for visual concepts (e.g., "a red car", "people shaking hands") and find the exact timestamp.

## 🛠️ Tech Stack

  * **Language:** Python 3.10+
  * **Framework:** FastAPI (High-performance API)
  * **AI Models:**
      * **Audio:** OpenAI Whisper (`base` model by default)
      * **Vision:** CLIP (`clip-ViT-B-32`) via `sentence-transformers`
      * **LLM:** OpenAI API (`gpt-4o`)
  * **Processing:** FFmpeg (Video/Audio extraction), PyTorch
  * **Task Queue:** FastAPI BackgroundTasks

## 📦 Installation

### 1\. Prerequisites

Ensure you have **FFmpeg** installed on your system.

  * **Mac:** `brew install ffmpeg`
  * **Windows:** `choco install ffmpeg` (or download binaries)
  * **Linux:** `sudo apt install ffmpeg`

### 2\. Clone & Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/video-ai-engine.git
cd video-ai-engine

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3\. Configuration

Create a `.env` file in the root directory and add your OpenAI API key (required for Summarization only).

```ini
# .env file
OPENAI_API_KEY=sk-proj-12345...
```

*Note: Transcription and Visual Search run locally and do not require an API key.*

## 🏃‍♂️ Usage

### Start the Server

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### Interactive Documentation

Open your browser to `http://127.0.0.1:8000/docs` to see the Swagger UI. You can test all endpoints directly from there.

## 📡 API Endpoints

### 1\. Upload Video

**`POST /upload-video/`**

  * **Input:** `.mp4` file
  * **Action:** Uploads file and triggers background transcription (Whisper).
  * **Returns:** `video_id`

### 2\. Check Status

**`GET /status/{video_id}`**

  * **Input:** `video_id`
  * **Returns:** Status of the transcription and a preview of the text.

### 3\. Generate Summary

**`POST /summarize/{video_id}`**

  * **Input:** `video_id`
  * **Action:** Sends the transcript to OpenAI GPT-4.
  * **Returns:** Abstract and Key Takeaways.

### 4\. Process Visuals (Index)

**`POST /process-visual/{video_id}`**

  * **Input:** `video_id`
  * **Action:** Extracts frames every 5 seconds and converts them to vector embeddings (CLIP).
  * **Note:** This is a heavy process. Check server logs for progress.

### 5\. Semantic Search

**`GET /search/{video_id}?query=...`**

  * **Input:** `video_id`, `query` (e.g., "dog running")
  * **Returns:** Top 3 matching timestamps and confidence scores.

## 📂 Project Structure

```text
video_ai_engine/
│
├── main.py                # API Entry point & Routes
├── requirements.txt       # Python dependencies
├── .env                   # API Keys (GitIgnored)
│
├── services/              # AI Logic Modules
│   ├── audio.py           # Whisper (Video -> Text)
│   ├── llm.py             # OpenAI (Text -> Summary)
│   ├── vision.py          # FFmpeg (Video -> Frames)
│   └── search.py          # CLIP (Frames/Text -> Vectors)
│
└── uploads/               # Data Storage (GitIgnored)
    ├── {id}.mp4           # Raw Video
    ├── {id}_transcript.txt
    ├── {id}_vectors.pt    # Vector Embeddings
    └── frames/            # Extracted Images
```

## ⚠️ Notes

  * **First Run:** The first time you run transcription or visual processing, the system will download the AI models (Whisper \~1GB, CLIP \~500MB). This is normal.
  * **Performance:** Visual processing is CPU/GPU intensive. On a standard laptop, it processes at roughly 10x speed (10 min video takes \~1 min to index).