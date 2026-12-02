# 🎓 ClassIQ AI
### AI-Powered Online Class Quality Evaluation

ClassIQ AI is a prototype application designed to analyse recorded online classes and generate a preliminary assessment of teaching quality.

It processes the audio and video of a recorded class, transcribes the teacher's speech, identifies teaching-related indicators in the transcript, and generates a quality score with observations and improvement suggestions.

## 1. Features

- **Video processing:** Extracts representative video frames and basic video metadata using OpenCV.
- **Audio transcription:** Uses Faster-Whisper to convert class audio into text.
- **Teaching-quality assessment:** Analyses the transcript using five teaching indicators.
- **Quality classification:** Classifies the result as Poor, Average, Good, or Excellent.
- **Assessment report:** Displays the overall score, indicator breakdown, observations, strengths, and improvement suggestions.

## 2. Technology Stack

| Component | Technology |
|---|---|
| User interface | Streamlit |
| Programming language | Python |
| Speech transcription | Faster-Whisper |
| Video processing | OpenCV |
| Audio extraction | PyAV |
| Numerical processing | NumPy |

## 3. Project Structure

```text
classiq-ai/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
├── src/
│   ├── audio_processor.py
│   ├── video_processor.py
│   └── assessment_engine.py
│
└── README.md
```

## 4. Installation and Setup

### Prerequisites

- Python 3.12 recommended
- Git
- Internet connection for installing dependencies and downloading the Whisper model on first use

### Step 1: Clone the repository

```bash
git clone
