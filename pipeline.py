import os
import re
from typing import List, Tuple
from dotenv import load_dotenv
from pydantic import ValidationError

from models import (
    Flashcard,
    LearningPack,
    LectureSection,
    QuizQuestion,
    TranscriptSegment,
)

load_dotenv()

TIMESTAMP_LINE_RE = re.compile(
    r"^\[(\d{1,2}:\d{2})\s*[-–]\s*(\d{1,2}:\d{2})\]\s*(.+)$"
)


def ingest_transcript(raw_text: str) -> Tuple[List[TranscriptSegment], List[str]]:
    """Step 1: Parse timestamped transcript lines into validated segments."""
    warnings: List[str] = []
    segments: List[TranscriptSegment] = []

    if not raw_text or not raw_text.strip():
        return [], ["Empty transcript provided; no segments ingested."]

    lines = [line.strip() for line in raw_text.strip().splitlines() if line.strip()]
    for idx, line in enumerate(lines, start=1):
        match = TIMESTAMP_LINE_RE.match(line)
        if match:
            start_ts, end_ts, content = match.groups()
            segments.append(
                TranscriptSegment(
                    timestamp_start=start_ts,
                    timestamp_end=end_ts,
                    text=content.strip(),
                )
            )
        else:
            warnings.append(
                f"Line {idx} lacked explicit [MM:SS - MM:SS] timestamps; assigned fallback span."
            )
            segments.append(
                TranscriptSegment(
                    timestamp_start="00:00",
                    timestamp_end="00:00",
                    text=line,
                )
            )

    return segments, warnings


def _extract_key_concepts(text: str, max_items: int = 4) -> List[str]:
    """Extract clean key terms/phrases without fabricating outside facts."""
    # Look for capitalized multi-word or technical terms
    candidates = re.findall(r"\b[A-Z][a-zA-Z0-9\-]{2,}(?:\s+[A-Z][a-zA-Z0-9\-]{2,})*\b", text)
    stop_phrases = {"Welcome", "By", "In", "The", "If", "A", "An", "This", "That"}
    concepts: List[str] = []
    for item in candidates:
        cleaned = item.strip()
        if cleaned not in stop_phrases and cleaned not in concepts:
            concepts.append(cleaned)
        if len(concepts) >= max_items:
            break

    if not concepts:
        words = [w.strip(".,!?;:()").lower() for w in text.split() if len(w) > 5]
        for w in words:
            if w not in concepts:
                concepts.append(w)
            if len(concepts) >= max_items:
                break

    return concepts or ["core lecture concept"]


def _summarize_segment_text(text: str) -> str:
    """Create a concise summary grounded directly in the segment text."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if len(sentences) <= 2:
        return text.strip()
    return f"{sentences[0]} {sentences[-1]}"


def _make_source_quote(text: str, max_len: int = 140) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max_len - 3].rstrip() + "..."


def build_learning_pack(
    raw_text: str,
    lecture_title: str = "Lecture Learning Pack",
) -> LearningPack:
    """
    Execute the 4-step pipeline:
    1. Transcript ingestion
    2. Sectioning
    3. Summaries & key concepts
    4. Flashcards & quiz with traceable timestamp spans
    """
    _ = os.getenv("MODEL_NAME", "gpt-4o-mini")
    segments, warnings = ingest_transcript(raw_text)

    if not segments:
        try:
            return LearningPack(
                lecture_title=lecture_title.strip() or "Untitled Lecture",
                total_segments=0,
                sections=[],
                flashcards=[],
                quiz=[],
                warnings=warnings,
            )
        except ValidationError as exc:
            raise ValueError(f"Invalid empty learning pack: {exc}") from exc

    sections: List[LectureSection] = []
    flashcards: List[Flashcard] = []
    quiz: List[QuizQuestion] = []

    for idx, seg in enumerate(segments, start=1):
        span = f"{seg.timestamp_start} - {seg.timestamp_end}"
        concepts = _extract_key_concepts(seg.text)
        summary = _summarize_segment_text(seg.text)
        quote = _make_source_quote(seg.text)
        section_title = f"Part {idx}: {concepts[0].title()}"

        sections.append(
            LectureSection(
                section_id=idx,
                title=section_title,
                timestamp_span=span,
                summary=summary,
                key_concepts=concepts,
                source_quote=quote,
            )
        )

        # Flashcard grounded in this segment
        primary_concept = concepts[0]
        flashcards.append(
            Flashcard(
                front=f"What is explained about '{primary_concept}' in {section_title}?",
                back=summary,
                timestamp_span=span,
                source_quote=quote,
            )
        )

        # Multiple-choice quiz question grounded in this segment
        correct_opt = f"A) {summary[:95]}{'...' if len(summary) > 95 else ''}"
        distractor_1 = "B) A topic not covered in this lecture segment."
        distractor_2 = "C) A hardware-only step unrelated to the transcript span."
        distractor_3 = "D) Deprecated without replacement in the source material."

        quiz.append(
            QuizQuestion(
                question=f"[{span}] Which statement best reflects {section_title}?",
                options=[correct_opt, distractor_1, distractor_2, distractor_3],
                correct_answer=correct_opt,
                explanation=f"Supported by transcript span [{span}]: \"{quote}\"",
                timestamp_span=span,
            )
        )

    return LearningPack(
        lecture_title=lecture_title.strip() or "Untitled Lecture",
        total_segments=len(segments),
        sections=sections,
        flashcards=flashcards,
        quiz=quiz,
        warnings=warnings,
    )