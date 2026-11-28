import json
from pathlib import Path
import streamlit as st

from pipeline import build_learning_pack

st.set_page_config(
    page_title="Lecture-to-Learning-Pack Pipeline",
    page_icon="📚",
    layout="wide",
)

st.title("Lecture-to-Learning-Pack Pipeline")
st.caption(
    "4-Step Workflow: Transcript Ingestion → Sectioning → Summaries → Flashcards & Quiz with Traceable Timestamps"
)

default_transcript_path = Path("sample_transcript.txt")
default_text = (
    default_transcript_path.read_text(encoding="utf-8")
    if default_transcript_path.exists()
    else "[00:00 - 01:00] Sample lecture segment about structured learning."
)

with st.sidebar:
    st.header("Lecture Input")
    lecture_title = st.text_input("Lecture Title", value="Control Systems Fundamentals")
    uploaded_file = st.file_uploader("Upload transcript (.txt)", type=["txt"])

transcript_input = (
    uploaded_file.read().decode("utf-8")
    if uploaded_file is not None
    else st.text_area("Transcript (use [MM:SS - MM:SS] spans)", value=default_text, height=260)
)

if st.button("Generate Learning Pack", type="primary"):
    pack = build_learning_pack(transcript_input, lecture_title=lecture_title)

    if pack.warnings:
        for w in pack.warnings:
            st.warning(w)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Segments Ingested", pack.total_segments)
    col2.metric("Sections", len(pack.sections))
    col3.metric("Flashcards", len(pack.flashcards))
    col4.metric("Quiz Questions", len(pack.quiz))

    tab_sections, tab_cards, tab_quiz, tab_json = st.tabs(
        ["Sections & Summaries", "Flashcards", "Quiz", "Export JSON"]
    )

    with tab_sections:
        for sec in pack.sections:
            with st.expander(f"{sec.title}  |  Span: [{sec.timestamp_span}]", expanded=True):
                st.write(f"**Summary:** {sec.summary}")
                st.write(f"**Key Concepts:** {', '.join(sec.key_concepts)}")
                st.caption(f"Source Quote [{sec.timestamp_span}]: \"{sec.source_quote}\"")

    with tab_cards:
        for idx, card in enumerate(pack.flashcards, start=1):
            st.markdown(f"**Card {idx} (`[{card.timestamp_span}]`)**")
            st.write(f"- **Front:** {card.front}")
            st.write(f"- **Back:** {card.back}")
            st.caption(f"Evidence: \"{card.source_quote}\"")
            st.divider()

    with tab_quiz:
        for idx, q in enumerate(pack.quiz, start=1):
            st.markdown(f"**Q{idx}. {q.question}**")
            for opt in q.options:
                st.write(f"  {opt}")
            st.success(f"Answer: {q.correct_answer}")
            st.caption(q.explanation)
            st.divider()

    with tab_json:
        json_str = json.dumps(pack.model_dump(mode="json"), indent=2)
        st.code(json_str, language="json")
        st.download_button(
            label="Download Learning Pack JSON",
            data=json_str,
            file_name="learning_pack.json",
            mime="application/json",
        )