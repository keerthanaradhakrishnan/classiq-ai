
import streamlit as st

from src.video_processor import extract_video_frames


st.set_page_config(
    page_title="ClassIQ AI",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 ClassIQ AI")
st.subheader("AI-Powered Online Class Quality Evaluator")

st.markdown(
    "Upload an online class recording to begin "
    "the multimodal quality assessment."
)

uploaded_file = st.file_uploader(
    "Upload class recording",
    type=["mp4", "mov", "webm"]
)

if uploaded_file:

    video_bytes = uploaded_file.getvalue()

    st.video(video_bytes)

    if st.button(
        "🔍 Analyse Class Recording",
        type="primary"
    ):

        with st.spinner(
            "Processing video and extracting frames..."
        ):

            try:
                metadata, frames = extract_video_frames(
                    video_bytes,
                    max_frames=8
                )

                st.success(
                    "Video processing completed!"
                )

                st.header("📊 Video Information")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Duration",
                    f"{metadata['duration_seconds']} sec"
                )

                col2.metric(
                    "Resolution",
                    f"{metadata['width']} × "
                    f"{metadata['height']}"
                )

                col3.metric(
                    "Extracted Frames",
                    len(frames)
                )

                st.header("🎬 Extracted Video Frames")

                columns = st.columns(2)

                for index, frame in enumerate(frames):

                    with columns[index % 2]:

                        st.image(
                            frame["image"],
                            caption=(
                                f"Timestamp: "
                                f"{frame['timestamp']} seconds"
                            ),
                            use_container_width=True
                        )

                st.info(
                    "Video processing is complete. "
                    "Audio transcription and AI teaching "
                    "evaluation will be added next."
                )

            except Exception as error:

                st.error(
                    f"Video processing failed: {error}"
                )
