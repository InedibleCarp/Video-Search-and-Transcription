import os
import ffmpeg
import sys

def extract_frames(video_path: str, output_folder: str, interval_seconds: int = 5):
    """
    Extracts frames from a video at regular intervals and saves them as .jpg files.

    Args:
        video_path: Full path to the input mp4 file.
        output_folder: Where to save the resulting images.
        interval_seconds: How often to take a snapshot (default every 5s).
    """
    # 1. Setup directories
    if not os.path.exists(video_path):
        print(f"Error: Video file not found at {video_path}")
        return []
        
    os.makedirs(output_folder, exist_ok=True)
    print(f"Starting frame extraction for: {os.path.basename(video_path)}")

    # 2. Get Video Information (Need total duration)
    try:
        # Run ffprobe to get metadata
        probe = ffmpeg.probe(video_path)
        # Find video stream info and duration
        video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
        total_duration = float(video_stream['duration'])
    except Exception as e:
        print(f"Error reading video metadata: {e}")
        return []

    extracted_meta = []
    current_time = 0
    frame_count = 0

    # 3. Loop through time intervals
    while current_time < total_duration:
        # Define output filename like: frame_0001_5s.jpg
        filename = f"frame_{frame_count:04d}_{int(current_time)}s.jpg"
        output_path = os.path.join(output_folder, filename)

        try:
            # The FFmpeg magic command:
            # -ss: Seek to timestamp
            # -vframes 1: take exactly one snapshot
            # -q:v 2: High JPG quality (lower number = higher quality, range 2-31)
            (
                ffmpeg
                .input(video_path, ss=current_time)
                .output(output_path, vframes=1, **{'q:v': 2}, loglevel="error")
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            # Keep track of successfully extracted frames
            extracted_meta.append({
                "filename": filename,
                "path": output_path,
                "timestamp": current_time
            })
            sys.stdout.write(f"\rExtracted frame at {int(current_time)}s / {int(total_duration)}s")
            sys.stdout.flush()

        except ffmpeg.Error as e:
            print(f"\nError extracting at {current_time}s: {e.stderr.decode()}")

        # Move to next interval
        current_time += interval_seconds
        frame_count += 1

    print(f"\nExtraction complete. {len(extracted_meta)} frames saved to {output_folder}")
    return extracted_meta