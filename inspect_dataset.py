
import os
from pathlib import Path
from collections import Counter

DATASET_DIR = Path("dataset")

VIDEO_EXTENSIONS = {
    ".mp4", ".mov", ".avi", ".mkv",
    ".webm", ".mpeg", ".mpg"
}

def inspect_dataset():

    if not DATASET_DIR.exists():
        print("Dataset folder not found!")
        return

    print("\n===== CLASSIQ AI DATASET REPORT =====\n")

    total_videos = 0
    total_size = 0

    for folder in sorted(DATASET_DIR.iterdir()):

        if not folder.is_dir():
            continue

        video_files = [
            f for f in folder.rglob("*")
            if f.is_file()
            and f.suffix.lower() in VIDEO_EXTENSIONS
        ]

        extensions = Counter(
            f.suffix.lower() for f in video_files
        )

        folder_size = sum(
            f.stat().st_size for f in video_files
        )

        total_videos += len(video_files)
        total_size += folder_size

        print(f"\nCategory: {folder.name}")
        print(f"Videos: {len(video_files)}")
        print(f"Size: {folder_size / (1024**3):.2f} GB")
        print(f"Formats: {dict(extensions)}")

    print("\n====================================")
    print(f"TOTAL VIDEOS: {total_videos}")
    print(f"TOTAL SIZE: {total_size / (1024**3):.2f} GB")
    print("====================================")


if __name__ == "__main__":
    inspect_dataset()
