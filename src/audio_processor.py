
import os
import tempfile

import av
import numpy as np
from faster_whisper import WhisperModel


def load_whisper_model(model_size="base"):
    """
    Load the Whisper speech-recognition model.
    Runs locally on your computer.
    """
    return WhisperModel(
        model_size,
        device="cpu",
        compute_type="int8"
    )


def extract_audio(video_bytes, filename):
    """
    Extract mono, 16 kHz audio from a video using PyAV.
    Returns audio as a NumPy array.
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

        container = av.open(temp_path)

        try:
            audio_streams = container.streams.audio

            if not audio_streams:
                raise ValueError("No audio track found in this video.")

            resampler = av.AudioResampler(
                format="s16",
                layout="mono",
                rate=16000
            )

            audio_chunks = []

            for frame in container.decode(audio=0):
                converted_frames = resampler.resample(frame)

                if converted_frames:
                    for audio_frame in converted_frames:
                        chunk = audio_frame.to_ndarray()
                        audio_chunks.append(chunk.reshape(-1))

            # Flush any remaining resampled audio.
            remaining_frames = resampler.resample(None)

            if remaining_frames:
                for audio_frame in remaining_frames:
                    chunk = audio_frame.to_ndarray()
                    audio_chunks.append(chunk.reshape(-1))

            if not audio_chunks:
                raise ValueError("Could not extract audio from this video.")

            audio = np.concatenate(audio_chunks).astype(np.float32)

            # Convert 16-bit PCM values to the range -1.0 to 1.0.
            audio = audio / 32768.0

            return audio

        finally:
            container.close()

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def transcribe_video_audio(
    video_bytes,
    filename,
    model,
    language=None
):
    """
    Transcribe video audio and return timestamped speech segments.

    language=None allows Whisper to detect the language automatically.
    """

    audio = extract_audio(video_bytes, filename)

    segments, info = model.transcribe(
        audio,
        language=language,
        beam_size=5,
        vad_filter=True
    )

    transcript_segments = []

    for segment in segments:
        transcript_segments.append({
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": segment.text.strip()
        })

    full_text = " ".join(
        item["text"] for item in transcript_segments
    )

    return {
        "language": info.language,
        "language_probability": round(
            info.language_probability, 3
        ),
        "duration": round(len(audio) / 16000, 2),
        "segments": transcript_segments,
        "full_text": full_text
    }
