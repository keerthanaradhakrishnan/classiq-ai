
import streamlit as st
import time

from src.video_processor import extract_video_frames
from src.audio_processor import (
    load_whisper_model,
    transcribe_video_audio
)
from src.assessment_engine import (
    analyse_transcript,
    classify_quality
)


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="ClassIQ AI | Classroom Intelligence",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# FUTURISTIC NAVY THEME
# ==========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #080F20;
    --panel: #111D34;
    --panel-light: #172743;
    --cyan: #42D9F5;
    --blue: #438BFF;
    --text: #F1F6FF;
    --muted: #9BAEC9;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, #142A4B 0%, transparent 40%),
        linear-gradient(145deg, #080F20, #0B1428 60%, #101D36);
    color: var(--text);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #0A1428;
    border-right: 1px solid #233653;
}

[data-testid="stSidebar"] * {
    color: #E7F1FF;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #142C50, #10213C 65%, #142D4C);
    border: 1px solid #29476D;
    border-radius: 22px;
    padding: 32px;
    margin-bottom: 25px;
    box-shadow: 0 15px 45px rgba(0,0,0,0.25);
}

.eyebrow {
    color: #55D9F5;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero-title {
    font-size: 2.7rem;
    font-weight: 800;
    color: #FFFFFF;
    margin: 10px 0 8px 0;
}

.hero-description {
    color: #B5C8E2;
    font-size: 1rem;
    line-height: 1.7;
    max-width: 750px;
}

.section-heading {
    color: #F1F6FF;
    font-size: 1.3rem;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 12px;
}

.panel {
    background: linear-gradient(145deg, #152541, #101C32);
    border: 1px solid #2A4161;
    border-radius: 17px;
    padding: 22px;
    margin-bottom: 16px;
}

.metric-label {
    color: #A9BCD7;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
}

.metric-value {
    color: #54DDF8;
    font-size: 2.2rem;
    font-weight: 800;
    margin-top: 8px;
}

.metric-caption {
    color: #91A8C8;
    font-size: 0.85rem;
    margin-top: 4px;
}

.score-number {
    color: #55DDF8;
    font-size: 3.4rem;
    font-weight: 800;
    line-height: 1.2;
}

.rating {
    display: inline-block;
    background: #173D52;
    border: 1px solid #36BDD9;
    color: #65E5F7;
    padding: 7px 15px;
    border-radius: 30px;
    font-weight: 700;
    margin-top: 8px;
}

.muted {
    color: #9BAEC9;
    font-size: 0.9rem;
}

.stButton > button {
    background: linear-gradient(100deg, #237DEB, #22B8D8);
    color: white;
    border: none;
    border-radius: 11px;
    font-weight: 700;
    padding: 0.65rem 1.2rem;
    transition: 0.2s ease;
    width: 100%;
}

.stButton > button:hover {
    background: linear-gradient(100deg, #3895FF, #43D9F5);
    color: white;
    border: none;
    box-shadow: 0 0 20px rgba(66,217,245,0.25);
}

[data-testid="stFileUploader"] {
    background: #12213A;
    border: 1px dashed #3B80BA;
    border-radius: 14px;
    padding: 15px;
}

[data-testid="stFileUploader"] section {
    background: transparent;
}

.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #347FFF, #42D9F5);
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border-color: #293D5C;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

@st.cache_resource
def get_whisper_model():
    return load_whisper_model("base")


def section_title(icon, title, subtitle=None):
    st.markdown(
        f'<div class="section-heading">{icon} {title}</div>',
        unsafe_allow_html=True
    )

    if subtitle:
        st.markdown(
            f'<div class="muted">{subtitle}</div>',
            unsafe_allow_html=True
        )


def metric_card(label, value, caption=""):
    st.markdown(f"""
    <div class="panel">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-caption">{caption}</div>
    </div>
    """, unsafe_allow_html=True)


def show_indicator(name, value):
    value = max(0, min(100, int(value)))

    st.markdown(
        f"""
        <div style="display:flex;justify-content:space-between;
        margin-top:14px;margin-bottom:5px;">
            <span style="color:#DCEAFF;font-weight:600;">
                {name}
            </span>
            <span style="color:#55DDF8;font-weight:700;">
                {value}/100
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.progress(value)


# ==========================================================
# SIDEBAR
# ==========================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:15px 5px 25px 5px;">
        <div style="font-size:2.4rem;">🎓</div>
        <div style="font-size:1.6rem;font-weight:800;color:#FFFFFF;">
            ClassIQ <span style="color:#42D9F5;">AI</span>
        </div>
        <div style="font-size:0.7rem;letter-spacing:2px;color:#91AACB;">
            CLASSROOM INTELLIGENCE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### ◈ Workspace")

    st.markdown("""
    <div style="background:#152844;border:1px solid #2B496C;
    border-radius:12px;padding:14px;">
        <div style="color:#53D9F5;font-weight:700;">
            CLASS ANALYSIS
        </div>
        <div style="font-size:0.8rem;color:#A9BCD7;margin-top:5px;">
            Upload, transcribe and evaluate recorded lessons.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### ◈ Assessment indicators")

    indicators = [
        "Student Interaction",
        "Encouragement",
        "Lesson Structure",
        "Explanation",
        "Practice & Application"
    ]

    for item in indicators:
        st.markdown(
            f"<div style='padding:6px 0;color:#C3D5ED;'>"
            f"◈ &nbsp; {item}</div>",
            unsafe_allow_html=True
        )

    st.divider()

    st.markdown("### ◈ About ClassIQ")

    st.caption(
        "An AI-assisted prototype for preliminary "
        "online teaching-quality assessment."
    )

    st.caption("Version 1.0 | Humaniti AI Challenge")


# ==========================================================
# HERO HEADER
# ==========================================================

st.markdown("""
<div class="hero">
    <div class="eyebrow">INTELLIGENT EDUCATION ANALYTICS</div>
    <div class="hero-title">
        ClassIQ <span style="color:#48D9F5;">AI</span>
    </div>
    <div class="hero-description">
        Understand teaching quality through intelligent
        classroom analysis. Process recorded lessons,
        explore speech patterns and discover actionable
        teaching insights.
    </div>
</div>
""", unsafe_allow_html=True)


# ==========================================================
# PRIVACY NOTICE
# ==========================================================

st.info(
    "🔒 Privacy notice: When running locally, recordings are "
    "processed on your machine. When using a hosted deployment, "
    "uploaded recordings are processed on the hosting server. "
    "Use only recordings you are authorised to process."
)


# ==========================================================
# UPLOAD SECTION
# ==========================================================

section_title(
    "📡",
    "Classroom Analysis Workspace",
    "Upload a recorded lesson to begin your assessment."
)

uploaded_file = st.file_uploader(
    "Choose your classroom recording",
    type=["mp4", "mov", "avi", "mkv", "webm"],
    help="Supported formats: MP4, MOV, AVI, MKV and WEBM."
)

if uploaded_file is not None:

    file_size = uploaded_file.size / (1024 * 1024)

    st.markdown(
        f"""
        <div class="panel">
            <div style="color:#53DDF5;font-weight:700;">
                ✓ RECORDING READY
            </div>
            <div style="font-size:1.1rem;color:#FFFFFF;
            font-weight:600;margin-top:8px;">
                {uploaded_file.name}
            </div>
            <div class="muted">
                File size: {file_size:.2f} MB
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    analyse_clicked = st.button(
        "🚀  Analyse Complete Class",
        type="primary",
        use_container_width=True
    )

else:

    st.markdown("""
    <div class="panel" style="text-align:center;padding:35px;">
        <div style="font-size:2.5rem;">📂</div>
        <div style="font-size:1.1rem;font-weight:700;color:#FFFFFF;">
            Your analysis starts here
        </div>
        <div class="muted" style="margin-top:8px;">
            Upload a class recording using the area above.
        </div>
    </div>
    """, unsafe_allow_html=True)

    analyse_clicked = False


# ==========================================================
# ANALYSIS WORKFLOW
# ==========================================================

if uploaded_file is not None and analyse_clicked:

    video_bytes = uploaded_file.getvalue()

    st.divider()

    section_title(
        "⚡",
        "Analysis in Progress",
        "Processing your recording through the ClassIQ pipeline."
    )

    # ------------------------------------------------------
    # VIDEO PROCESSING
    # ------------------------------------------------------

    section_title("🎥", "Video Intelligence")

    video_success = False

    try:

        with st.spinner("Extracting video frames and metadata..."):

            metadata, frames = extract_video_frames(
                video_bytes,
                uploaded_file.name
            )

        video_success = True

        st.success("Video frame extraction completed.")

        col1, col2, col3 = st.columns(3)

        with col1:
            metric_card(
                "Duration",
                f"{metadata['duration_seconds']:.1f}s",
                "Video length"
            )

        with col2:
            metric_card(
                "Resolution",
                f"{metadata['width']} × {metadata['height']}",
                "Video dimensions"
            )

        with col3:
            metric_card(
                "Frames",
                str(len(frames)),
                "Representative frames extracted"
            )

        if frames:

            with st.expander("Explore extracted video frames"):

                frame_columns = st.columns(2)

                for index, frame in enumerate(frames):

                    with frame_columns[index % 2]:

                        st.image(
                            frame["image"],
                            caption=f"Timestamp: {frame['timestamp']} sec",
                            width="stretch"
                        )

    except Exception as error:

        st.error(f"Video processing failed: {error}")

    # ------------------------------------------------------
    # AUDIO PROCESSING
    # ------------------------------------------------------

    st.divider()

    section_title("🎙️", "Speech Intelligence")

    try:

        with st.spinner(
            "Loading Whisper model and transcribing class audio. "
            "This may take several minutes..."
        ):

            model = get_whisper_model()

            result = transcribe_video_audio(
                video_bytes,
                uploaded_file.name,
                model
            )

        st.success("Audio transcription completed successfully.")

        col1, col2 = st.columns(2)

        with col1:
            metric_card(
                "Detected language",
                result["language"],
                "Speech recognition"
            )

        with col2:
            metric_card(
                "Audio duration",
                f"{result['duration']:.1f}s",
                "Processed audio length"
            )

        st.caption(
            f"Language detection confidence: "
            f"{result['language_probability']:.1%}"
        )

        # --------------------------------------------------
        # TRANSCRIPT
        # --------------------------------------------------

        with st.expander("📝 View complete class transcript"):

            st.text_area(
                "Recognised speech",
                value=result["full_text"],
                height=300
            )

        # --------------------------------------------------
        # TIMESTAMPED SPEECH
        # --------------------------------------------------

        with st.expander("⏱️ View timestamped speech segments"):

            if result["segments"]:

                for item in result["segments"]:

                    st.markdown(
                        f"""
                        <div style="padding:9px 12px;
                        margin-bottom:7px;background:#14233D;
                        border-left:3px solid #42D9F5;
                        border-radius:7px;color:#DCEAFF;">
                            <span style="color:#55DDF8;font-weight:700;">
                                {item['start']:.1f}s – {item['end']:.1f}s
                            </span>
                            <br>
                            {item['text']}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            else:

                st.warning("No speech segments were detected.")

        # ==================================================
        # QUALITY ASSESSMENT
        # ==================================================

        st.divider()

        section_title(
            "🧠",
            "ClassIQ Assessment Intelligence",
            "Preliminary teaching-quality indicators extracted "
            "from the recognised transcript."
        )

        assessment = analyse_transcript(
            result["full_text"],
            result["segments"]
        )

        quality = classify_quality(assessment["score"])

        score = assessment["score"]

        # --------------------------------------------------
        # MAIN SCORE
        # --------------------------------------------------

        st.markdown("""
        <div style="color:#9CB4D3;font-size:0.75rem;
        font-weight:700;letter-spacing:2px;margin-top:15px;">
            OVERALL CLASS QUALITY
        </div>
        """, unsafe_allow_html=True)

        score_col, rating_col = st.columns([1, 2])

        with score_col:

            st.markdown(
                f"""
                <div class="panel">
                    <div class="score-number">{score}<span
                    style="font-size:1.2rem;color:#91A8C8;">/100</span>
                    </div>
                    <div class="muted">Indicator score</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with rating_col:

            st.markdown(
                f"""
                <div class="panel" style="height:100%;">
                    <div class="metric-label">
                        PRELIMINARY QUALITY RATING
                    </div>
                    <div style="font-size:2rem;font-weight:800;
                    color:#FFFFFF;margin-top:12px;">
                        {quality}
                    </div>
                    <div class="rating">
                        CLASSIFICATION GENERATED
                    </div>
                    <div class="muted" style="margin-top:13px;">
                        Based on transcript indicator analysis
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.caption(
            "This preliminary score does not independently "
            "measure student understanding, actual engagement, "
            "or overall teaching effectiveness."
        )

        # --------------------------------------------------
        # INDICATOR BREAKDOWN
        # --------------------------------------------------

        section_title(
            "📊",
            "Teaching Indicator Breakdown",
            "Explore the five dimensions evaluated by ClassIQ."
        )

        with st.container(border=True):

            for name, value in assessment["components"].items():

                show_indicator(name, value)

        # --------------------------------------------------
        # OBSERVATIONS
        # --------------------------------------------------

        st.divider()

        section_title(
            "🔍",
            "Evidence & Observations"
        )

        if assessment["observations"]:

            for observation in assessment["observations"]:
                st.markdown(
                    f"""
                    <div class="panel" style="padding:14px;">
                        <span style="color:#55DDF8;">◈</span>
                        &nbsp; {observation}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:

            st.info("No observations were generated.")

        # --------------------------------------------------
        # STRENGTHS AND IMPROVEMENTS
        # --------------------------------------------------

        strength_col, improvement_col = st.columns(2)

        with strength_col:

            section_title("🌟", "Teaching Strengths")

            if assessment["strengths"]:

                for strength in assessment["strengths"]:
                    st.success(strength)

            else:

                st.info(
                    "No clear strengths were identified "
                    "by the preliminary transcript analysis."
                )

        with improvement_col:

            section_title("💡", "Areas for Improvement")

            if assessment["improvements"]:

                for improvement in assessment["improvements"]:
                    st.warning(improvement)

            else:

                st.info(
                    "No specific improvement indicators "
                    "were identified."
                )

        # --------------------------------------------------
        # CONFIDENCE
        # --------------------------------------------------

        st.divider()

        section_title("📌", "Assessment Confidence")

        st.markdown(
            f"""
            <div class="panel">
                <div style="color:#DCEAFF;line-height:1.7;">
                    {assessment["confidence"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # --------------------------------------------------
        # FINAL STATUS
        # --------------------------------------------------

        st.success(
            "ClassIQ analysis completed. Review the transcript "
            "and preliminary findings before drawing conclusions "
            "about teaching quality."
        )

    except Exception as error:

        st.error(
            f"Audio analysis or assessment failed: {error}"
        )

        st.info(
            "Check the application logs for further details. "
            "If the error concerns memory or model loading, "
            "the hosting environment may not have sufficient resources."
        )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:20px 5px;">
    <div style="font-size:1.1rem;font-weight:800;color:#FFFFFF;">
        ClassIQ <span style="color:#42D9F5;">AI</span>
    </div>
    <div style="font-size:0.75rem;color:#91A8C8;margin-top:7px;">
        INTELLIGENT CLASSROOM ANALYTICS
    </div>
    <div style="font-size:0.7rem;color:#667F9F;margin-top:12px;">
        Humaniti AI Challenge · Prototype v1.0
    </div>
</div>
""", unsafe_allow_html=True)