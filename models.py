from typing import List
from pydantic import BaseModel, Field


class TranscriptSegment(BaseModel):
    timestamp_start: str
    timestamp_end: str
    text: str


class LectureSection(BaseModel):
    section_id: int
    title: str
    timestamp_span: str
    summary: str
    key_concepts: List[str]
    source_quote: str


class Flashcard(BaseModel):
    front: str
    back: str
    timestamp_span: str
    source_quote: str


class QuizQuestion(BaseModel):
    question: str
    options: List[str]
    correct_answer: str
    explanation: str
    timestamp_span: str


class LearningPack(BaseModel):
    lecture_title: str
    total_segments: int
    sections: List[LectureSection]
    flashcards: List[Flashcard]
    quiz: List[QuizQuestion]
    warnings: List[str] = Field(default_factory=list)