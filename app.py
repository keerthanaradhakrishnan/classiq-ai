

import streamlit as st

from src.video_processor import extract_video_frames
from src.audio_processor import (
    load_whisper_model,
    transcribe_video_audio
)
from src.assessment_engine import (
    analyse_transcript,
    classify_quality
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ClassIQ AI",
    page_icon="🎓",
    layout="wide"
)


# --------------------------------------------------
# LOAD WHISPER MODEL
# --------------------------------------------------

@st.cache_resource
def get_whisper_model():
    return load_whisper_model("base")


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("🎓 ClassIQ AI")

st.subheader(
    "AI-Powered Online Class Quality Evaluation"
)

st.write(
    """
    Upload a recorded online class to analyse its video,
    transcribe its audio and generate a preliminary
    teaching-quality assessment.
    """
)

st.info(
    "Your uploaded recording is processed locally by this application. "
    "Assessment results are preliminary and should be reviewed critically."
)


# --------------------------------------------------
# VIDEO UPLOAD
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload your class recording",
    type=["mp4", "mov", "avi", "mkv", "webm"]
)


if uploaded_file is not None:

    st.success(f"Uploaded: {uploaded_file.name}")

    st.write(
        f"File size: {uploaded_file.size / (1024 * 1024):.2f} MB"
    )

    if st.button("Analyse Complete Class", type="primary"):

        video_bytes = uploaded_file.getvalue()

        # ==========================================
        # VIDEO ANALYSIS
        # ==========================================

        st.divider()
        st.header("🎥 Video Analysis")

        try:

            with st.spinner("Processing video frames..."):

                metadata, frames = extract_video_frames(
                    video_bytes,
                    uploaded_file.name
                )

            st.success("Video analysis completed!")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Duration",
                f"{metadata['duration_seconds']:.1f} sec"
            )

            col2.metric(
                "Resolution",
                f"{metadata['width']} × {metadata['height']}"
            )

            col3.metric(
                "Frames extracted",
                len(frames)
            )

            st.subheader("Extracted Video Frames")

            if frames:
                columns = st.columns(2)

                for index, frame in enumerate(frames):

                    with columns[index % 2]:

                        st.image(
                            frame["image"],
                            caption=(
                                f"Timestamp: "
                                f"{frame['timestamp']} sec"
                            ),
                            width="stretch"
                        )
            else:
                st.warning(
                    "No video frames could be extracted."
                )

        except Exception as error:

            st.error(
                f"Video analysis failed: {error}"
            )

        # ==========================================
        # AUDIO ANALYSIS
        # ==========================================

        st.divider()
        st.header("🎙️ Audio Analysis")

        try:

            with st.spinner(
                "Loading Whisper and transcribing class audio..."
            ):

                model = get_whisper_model()

                result = transcribe_video_audio(
                    video_bytes,
                    uploaded_file.name,
                    model
                )

            st.success("Audio transcription completed!")

            col1, col2 = st.columns(2)

            col1.metric(
                "Detected language",
                result["language"]
            )

            col2.metric(
                "Audio duration",
                f"{result['duration']:.1f} sec"
            )

            st.write(
                f"Language confidence: "
                f"{result['language_probability']:.1%}"
            )

            # --------------------------------------
            # FULL TRANSCRIPT
            # --------------------------------------

            st.subheader("📝 Class Transcript")

            st.text_area(
                "Recognised speech",
                value=result["full_text"],
                height=250
            )

            # --------------------------------------
            # TIMESTAMPED SPEECH
            # --------------------------------------

            st.subheader("⏱️ Timestamped Speech")

            if result["segments"]:

                for item in result["segments"]:

                    st.write(
                        f"**[{item['start']:.1f}s – "
                        f"{item['end']:.1f}s]** "
                        f"{item['text']}"
                    )

            else:

                st.warning(
                    "No speech segments were detected."
                )

            # ======================================
            # CLASS QUALITY ASSESSMENT
            # ======================================

            st.divider()

            st.header(
                "📊 ClassIQ Quality Assessment"
            )

            assessment = analyse_transcript(
                result["full_text"],
                result["segments"]
            )

            quality = classify_quality(
                assessment["score"]
            )

            st.subheader("Overall Assessment")

            col1, col2 = st.columns(2)

            col1.metric(
                "Preliminary Quality Rating",
                quality
            )

            col2.metric(
                "Transcript Indicator Score",
                f"{assessment['score']}/100"
            )

            st.caption(
                "This preliminary rating uses transcript-based "
                "language indicators. It does not independently "
                "measure student understanding, actual engagement "
                "or overall teaching effectiveness."
            )

            # --------------------------------------
            # OBSERVATIONS
            # --------------------------------------

            st.subheader(
                "🔍 Evidence and Observations"
            )

            for observation in assessment["observations"]:

                st.write("•", observation)

            # --------------------------------------
            # STRENGTHS
            # --------------------------------------

            st.subheader(
                "🌟 Teaching Strengths"
            )

            if assessment["strengths"]:

                for strength in assessment["strengths"]:

                    st.success(strength)

            else:

                st.write(
                    "No clear strengths were identified "
                    "by the preliminary transcript analysis."
                )

            # --------------------------------------
            # IMPROVEMENTS
            # --------------------------------------

            st.subheader(
                "💡 Areas for Improvement"
            )

            if assessment["improvements"]:

                for improvement in assessment["improvements"]:

                    st.warning(improvement)

            else:

                st.write(
                    "No specific improvement indicators "
                    "were identified."
                )

            # --------------------------------------
            # CONFIDENCE
            # --------------------------------------

            st.subheader(
                "📌 Assessment Confidence"
            )

            st.write(
                assessment["confidence"]
            )

            # --------------------------------------
            # SCORE BREAKDOWN
            # --------------------------------------

            st.subheader(
                "📈 Indicator Breakdown"
            )

            for name, value in assessment["components"].items():

                st.write(
                    f"**{name}: {value}/100**"
                )

                st.progress(value)

        except Exception as error:

            st.error(
                f"Audio analysis or assessment failed: {error}"
            )

        st.divider()

        st.success(
            "ClassIQ processing completed. "
            "Review the transcript and preliminary assessment "
            "before drawing conclusions about teaching quality."
        )

else:

    st.info(
        "Please upload a class recording to begin the analysis."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "ClassIQ AI | AI-Powered Online Class Quality Evaluation"
)