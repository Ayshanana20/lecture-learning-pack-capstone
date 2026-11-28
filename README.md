# Lecture-to-Learning-Pack Pipeline (AI Engineering Capstone)

## Problem Statement
Recorded lectures and long class transcripts are difficult for students to review efficiently. Manually breaking down transcripts into structured notes, flashcards, and self-test quizzes—while keeping track of exact timestamps—takes hours.

## Solution & 4-Step Workflow
The **Lecture-to-Learning-Pack Pipeline** converts raw timestamped lecture transcripts into a validated study package through four stages:
1. **Transcript Ingestion:** Parses `[MM:SS - MM:SS]` timestamped segments and flags unformatted lines.
2. **Sectioning:** Organizes transcript segments into clear study parts with preserved source spans.
3. **Summaries & Key Concepts:** Generates concise, grounded summaries and extracts core technical terms.
4. **Flashcards & Quiz Generation:** Produces study flashcards and multiple-choice quiz questions linked to exact timestamps and source quotes.

## Tech Stack
- **Language:** Python 3.10+
- **Web Interface:** Streamlit
- **Schema & Validation:** Pydantic v2
- **Environment Management:** `python-dotenv`

## Project Structure
- `app.py`: Interactive Streamlit web application with JSON export
- `pipeline.py`: 4-step transcript ingestion, sectioning, summarization, and study-pack generator
- `models.py`: Pydantic data models enforcing timestamp traceability
- `evaluate_pipeline.py`: Automated evaluation suite generating `evaluation_report.md`
- `sample_transcript.txt`: Synthetic Control Systems lecture transcript
- `evaluation_report.md`: Expected vs. actual test outcomes, safeguards, and limitations
- `Screenshots/`: Real application screenshots and test outputs
- `presentation.pdf`: Capstone project presentation slides

## Setup & Usage
1. Install dependencies:
   ```powershell
   pip install -r requirements.txt