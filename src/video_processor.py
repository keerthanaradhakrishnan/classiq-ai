
import cv2
import os
import tempfile
import numpy as np
from PIL import Image


def extract_video_frames(video_bytes, filename, max_frames=8):
    """
    Extract representative frames from an uploaded class recording.
    Returns video metadata and sampled frames.
    """

    extension = os.path.splitext(filename)[1].lower()

    if extension not in [".mp4", ".mov", ".avi", ".mkv", ".webm"]:
        raise ValueError("Unsupported video format.")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as temp_file:
            temp_file.write(video_bytes)
            temp_path = temp_file.name

        cap = cv2.VideoCapture(temp_path)

        if not cap.isOpened():
            raise ValueError(
                "Could not open this video. Please try another recording."
            )

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        if fps <= 0 or total_frames <= 0:
            raise ValueError("Unable to read video information.")

        duration = total_frames / fps

        sample_count = min(max_frames, total_frames)
        frame_positions = np.linspace(
            0, total_frames - 1, sample_count, dtype=int
        )

        extracted_frames = []

        for position in frame_positions:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(position))
            success, frame = cap.read()

            if success:
                timestamp = position / fps
                frame_rgb = cv2.cvtColor(
                    frame, cv2.COLOR_BGR2RGB
                )
                image = Image.fromarray(frame_rgb)

                extracted_frames.append({
                    "timestamp": round(timestamp, 2),
                    "image": image
                })

        cap.release()

        metadata = {
            "duration_seconds": round(duration, 2),
            "fps": round(fps, 2),
            "width": width,
            "height": height,
            "total_frames": total_frames
        }

        return metadata, extracted_frames

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
