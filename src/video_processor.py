
import cv2
import tempfile
import os
import numpy as np

from io import BytesIO
from PIL import Image


def extract_video_frames(
    video_bytes: bytes,
    max_frames: int = 8
):
    """
    Extract representative frames from a video.

    Returns:
        metadata: video properties
        frames: timestamped PIL images
    """

    temp_path = None
    cap = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".mp4",
            delete=False
        ) as temp_file:
            temp_file.write(video_bytes)
            temp_path = temp_file.name

        cap = cv2.VideoCapture(temp_path)

        if not cap.isOpened():
            raise ValueError(
                "Unable to open the uploaded video."
            )

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(
            cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        width = int(
            cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        height = int(
            cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        duration = (
            total_frames / fps
            if fps and fps > 0
            else 0
        )

        metadata = {
            "duration_seconds": round(duration, 2),
            "fps": round(fps, 2),
            "width": width,
            "height": height,
            "total_frames": total_frames
        }

        if total_frames <= 0 or duration <= 0:
            raise ValueError(
                "Video has no readable frames."
            )

        sample_count = min(max_frames, total_frames)

        frame_indices = np.linspace(
            0,
            total_frames - 1,
            sample_count,
            dtype=int
        )

        frames = []

        for frame_index in frame_indices:
            cap.set(
                cv2.CAP_PROP_POS_FRAMES,
                int(frame_index)
            )

            success, frame = cap.read()

            if not success:
                continue

            timestamp = (
                frame_index / fps
                if fps > 0
                else 0
            )

            frame_rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            image = Image.fromarray(frame_rgb)

            frames.append({
                "timestamp": round(timestamp, 2),
                "image": image
            })

        if not frames:
            raise ValueError(
                "Could not extract video frames."
            )

        return metadata, frames

    finally:
        if cap is not None:
            cap.release()

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
