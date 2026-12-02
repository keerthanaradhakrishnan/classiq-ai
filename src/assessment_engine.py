
import re


# These phrases are indicators to look for, not proof of teaching quality.
INDICATORS = {
    "Student interaction": [
        r"\bwhat do you think\b",
        r"\bwhy do you think\b",
        r"\bcan you explain\b",
        r"\bwho can tell me\b",
        r"\bcan anyone tell me\b",
        r"\bany questions\b",
        r"\bwould you like to answer\b",
        r"\btell me your answer\b",
        r"\bwhat is your answer\b",
        r"\bwhose turn\b",
        r"\blet's hear from\b",
        r"\bwhat would you do\b",
        r"\bwhich one would you choose\b",
        r"\bwhat move would you make\b",
        r"\bwhich move\b",
        r"\bcan you show me\b",
        r"\bshow me how\b",
        r"\bwhat happens if\b",
        r"\bcan you find\b",
        r"\bwho wants to try\b",
        r"\bdo you agree\b",
    ],

    "Practice and application": [
        r"\byour turn\b",
        r"\btry this\b",
        r"\bgive it a try\b",
        r"\blet's practise\b",
        r"\blet's practice\b",
        r"\bsolve this\b",
        r"\bwork it out\b",
        r"\btry to solve\b",
        r"\bplay a game\b",
        r"\blet's play\b",
        r"\bdo this exercise\b",
        r"\bcomplete this task\b",
        r"\bsolve the puzzle\b",
        r"\bfind the best move\b",
        r"\bmake your move\b",
        r"\bplay your move\b",
        r"\bplay against\b",
        r"\bstart the game\b",
        r"\btry to checkmate\b",
        r"\bfind a checkmate\b",
        r"\bmove your piece\b",
        r"\bwhich piece\b",
        r"\bpractise this position\b",
        r"\bpractice this position\b",
        r"\btry a few puzzles\b",
        r"\bwhat will be the best move\b",
        r"\bwhat should we do\b",
        r"\bwho's turn\b",
        r"\bnext one\b",
        r"\bsolve the puzzle\b",
        r"\bfind the best move\b",
        r"\bwhich move is correct\b",
    ],
    "Encouragement": [
        r"\bwell done\b",
        r"\bgood job\b",
        r"\bexcellent work\b",
        r"\bgreat answer\b",
        r"\bthat's correct\b",
        r"\bkeep trying\b",
        r"\bdon't worry\b",
        r"\bthat's a good attempt\b",
        r"\bvery good\b",
        r"\bthank you for trying\b",
    ],
    "Lesson structure": [
        r"\btoday we will\b",
        r"\btoday's lesson\b",
        r"\blearning objective\b",
        r"\blet us begin\b",
        r"\bto start with\b",
        r"\bfirst of all\b",
        r"\bnext we will\b",
        r"\bfinally\b",
        r"\bto summarise\b",
        r"\bin conclusion\b",
        r"\blet's recap\b",
        r"\bhomework\b",
    ],
    "Explanation": [
        r"\bfor example\b",
        r"\bthis means\b",
        r"\bin other words\b",
        r"\blet me explain\b",
        r"\bthe reason is\b",
        r"\bbecause\b",
        r"\bremember that\b",
        r"\bimagine that\b",
        r"\bsuppose that\b",
        r"\bstep by step\b",
    ],
}


def _format_timestamp(seconds):
    """Convert seconds into a readable mm:ss or hh:mm:ss timestamp."""
    seconds = max(0, int(seconds))

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    remaining = seconds % 60

    if hours:
        return f"{hours:02d}:{minutes:02d}:{remaining:02d}"

    return f"{minutes:02d}:{remaining:02d}"


def _prepare_segments(transcript, segments):
    """
    Use timestamped speech segments when supplied.
    Otherwise, assess the full transcript without timestamps.
    """
    prepared = []

    if segments:
        for segment in segments:
            segment_text = str(segment.get("text", "")).strip()

            if not segment_text:
                continue

            prepared.append({
                "text": segment_text,
                "start": segment.get("start"),
                "end": segment.get("end"),
            })

    if not prepared and transcript:
        prepared.append({
            "text": transcript,
            "start": None,
            "end": None,
        })

    return prepared


def _find_evidence(segments, patterns):
    """Find matching transcript segments and retain their timestamps."""
    evidence = []

    for segment in segments:
        text = segment["text"]
        lower = text.lower()

        matched = [
            pattern
            for pattern in patterns
            if re.search(pattern, lower)
        ]

        if not matched:
            continue

        start = segment["start"]

        timestamp = (
            _format_timestamp(start)
            if start is not None
            else None
        )

        evidence.append({
            "timestamp": timestamp,
            "text": text[:220],
            "matches": len(matched),
        })

    return evidence


def _indicator_score(evidence_count):
    """
    Convert detected evidence into a transparent indicator level.
    This is not a validated teaching-quality measurement.
    """
    if evidence_count == 0:
        return 0
    elif evidence_count == 1:
        return 25
    elif evidence_count == 2:
        return 50
    elif evidence_count <= 4:
        return 75

    return 100


def analyse_transcript(transcript, segments=None):
    """
    Assess a class transcript using transparent language indicators.

    Optional `segments` should be a list of dictionaries containing:
    start, end and text.

    This is a preliminary heuristic. It cannot establish actual student
    understanding, engagement or overall teaching effectiveness.
    """

    text = (transcript or "").strip()

    if not text:
        return {
            "score": 0,
            "components": {},
            "observations": [
                "No speech transcript was available for assessment."
            ],
            "strengths": [],
            "improvements": [
                "Check the recording's audio and transcription."
            ],
            "evidence": {},
            "confidence": "Very low",
        }

    words = re.findall(r"\b[\w']+\b", text)
    word_count = len(words)

    prepared_segments = _prepare_segments(text, segments)

    evidence = {}
    components = {}

    for category, patterns in INDICATORS.items():
        category_evidence = _find_evidence(
            prepared_segments,
            patterns
        )

        evidence[category] = category_evidence
        components[category] = _indicator_score(
            len(category_evidence)
        )

    # Equal weighting across the five observable indicator categories.
    score = round(
        sum(components.values()) / len(components)
    )

    strengths = []
    improvements = []

    descriptions = {
        "Student interaction": (
            "The transcript contains language inviting students "
            "to respond, explain or contribute."
        ),
        "Encouragement": (
            "Positive feedback or encouragement language appears "
            "in the transcript."
        ),
        "Lesson structure": (
            "The transcript contains language associated with "
            "introductions, sequencing or lesson summaries."
        ),
        "Explanation": (
            "The transcript contains explanatory language, "
            "reasoning or examples."
        ),
        "Practice and application": (
            "The transcript contains references to student practice, "
            "problem-solving or learning activities."
        ),
    }

    suggestions = {
        "Student interaction": (
            "Consider adding more open-ended questions and giving "
            "students time to explain their reasoning."
        ),
        "Encouragement": (
            "Consider using specific, constructive feedback that "
            "recognises students' effort and progress."
        ),
        "Lesson structure": (
            "Consider stating the lesson goal at the beginning and "
            "recapping the main learning points at the end."
        ),
        "Explanation": (
            "Consider adding step-by-step explanations and examples "
            "when introducing difficult concepts."
        ),
        "Practice and application": (
            "Consider including a short activity or problem that lets "
            "students apply the concept themselves."
        ),
    }

    for category, category_evidence in evidence.items():
        count = len(category_evidence)

        if count >= 2:
            strengths.append(descriptions[category])
        elif count == 0:
            improvements.append(
                suggestions[category]
            )
        else:
            observations_text = (
                f"Some evidence of {category.lower()} was detected, "
                "but it appeared limited in the transcript."
            )
            improvements.append(observations_text)

    observations = [
        f"The transcript contains approximately {word_count} words.",
        (
            f"Assessment examined {len(prepared_segments)} "
            "transcript segment(s)."
        ),
        (
            "Timestamped evidence is available."
            if segments
            else "No timestamped segments were supplied."
        ),
        (
            "The five indicator categories are student interaction, "
            "encouragement, lesson structure, explanation, "
            "and practice/application."
        ),
    ]

    if word_count < 100:
        confidence = "Very low — transcript is too short for a useful overview."
    elif word_count < 500:
        confidence = "Low — limited transcript evidence."
    elif segments:
        confidence = (
            "Limited — based on transcript indicators; "
            "speech recognition may contain errors."
        )
    else:
        confidence = (
            "Limited — transcript indicators only; "
            "timestamps were unavailable."
        )

    return {
        "score": score,
        "components": components,
        "observations": observations,
        "strengths": strengths,
        "improvements": improvements,
        "evidence": evidence,
        "confidence": confidence,
    }


def classify_quality(score):
    """Convert the preliminary indicator score into a quality band."""

    if score < 40:
        return "Poor"
    elif score < 60:
        return "Average"
    elif score < 80:
        return "Good"

    return "Excellent"
