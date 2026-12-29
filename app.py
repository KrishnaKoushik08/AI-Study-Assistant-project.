import os
from io import BytesIO

import streamlit as st
from google import genai
from pypdf import PdfReader

st.set_page_config(
    page_title="Smart AI Study Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main {background: #f7f8fc;}
    .block-container {padding-top: 2rem; padding-bottom: 3rem;}
    .hero {
        padding: 1.5rem 1.7rem; border-radius: 18px;
        background: linear-gradient(115deg, #283593, #6a1b9a);
        color: white; margin-bottom: 1.2rem;
    }
    .hero h1 {color: white; margin-bottom: .3rem;}
    .hero p {color: #f1edff; margin-bottom: 0;}
    [data-testid="stMetric"] {
        background: white; padding: 1rem; border-radius: 12px;
        border: 1px solid #e8eaf2;
    }
    .small-note {color: #666; font-size: .88rem;}
</style>
""", unsafe_allow_html=True)

def get_api_key():
    try:
        return st.secrets.get("GOOGLE_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")
    except Exception:
        return os.getenv("GOOGLE_API_KEY", "")

def get_model():
    try:
        return st.secrets.get("GEMINI_MODEL", "gemini-3.8-flash")
    except Exception:
        return os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

def make_client():
    key = get_api_key()
    if not key:
        return None
    return genai.Client(api_key=key)

def ask_gemini(prompt, source_text=""):
    client = make_client()
    if client is None:
        raise RuntimeError(
            "Gemini API key is missing. Add GOOGLE_API_KEY to "
            "Streamlit Secrets or your local environment."
        )
    model = get_model()
    full_prompt = f"""
You are a careful, friendly study assistant for college students.
Use simple language and clear headings. Base source-based answers only
on the supplied study material. If information is missing, say so.
Do not invent facts, citations, page numbers, or answers.

STUDY MATERIAL:
{source_text[:45000] if source_text else "No uploaded study material was supplied."}

STUDENT REQUEST:
{prompt}
"""
    response = client.models.generate_content(model=model, contents=full_prompt)
    answer = getattr(response, "text", None)
    if not answer:
        raise RuntimeError("The AI returned an empty response. Please try again.")
    return answer

def show_result(label, prompt, source_text=""):
    with st.spinner("Gemini is preparing your result..."):
        try:
            result = ask_gemini(prompt, source_text)
            st.markdown(f"### {label}")
            st.markdown(result)
            st.session_state["last_ai_result"] = result
            st.caption("AI-generated content. Verify important facts against your textbook or teacher's notes.")
        except Exception as exc:
            st.error(f"Could not generate a response: {exc}")

st.markdown("""
<div class="hero">
  <h1>📚 Smart AI Study Assistant</h1>
  <p>Understand your study material, practise questions, and plan your learning.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ Study Workspace")
    st.write("Upload your material to use it across the study tools.")
    uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
    source_text = ""
    if uploaded_file is not None:
        try:
            reader = PdfReader(BytesIO(uploaded_file.getvalue()))
            pages = []
            for page in reader.pages:
                pages.append(page.extract_text() or "")
            source_text = "\n\n".join(pages).strip()
            if source_text:
                st.success(f"Loaded {len(reader.pages)} PDF page(s).")
            else:
                st.warning("No selectable text found. This PDF may be scanned; paste its text below.")
        except Exception as exc:
            st.error(f"Could not read this PDF: {exc}")

    pasted_text = st.text_area(
        "Or paste study material",
        height=150,
        placeholder="Paste your notes or textbook text here...",
    )
    if pasted_text.strip():
        source_text = pasted_text.strip()

    st.divider()
    st.caption(f"Model setting: `{get_model()}`")
    if get_api_key():
        st.success("API key detected")
    else:
        st.warning("API key not configured yet")

if "last_ai_result" not in st.session_state:
    st.session_state["last_ai_result"] = ""

c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Study tools", "6")
with c2:
    st.metric("Material", "PDF / Text")
with c3:
    st.metric("AI engine", "Gemini")

if not source_text:
    st.info("Start by uploading a PDF or pasting your study material in the left sidebar. You can also use the doubt solver without a document.")

tabs = st.tabs([
    "📝 Summarizer", "❓ MCQ Generator", "💬 Doubt Solver",
    "🗂️ Flashcards", "📅 Study Planner", "ℹ️ About"
])

with tabs[0]:
    st.subheader("AI Notes Summarizer")
    level = st.selectbox("Summary level", ["Quick revision", "Detailed notes", "Beginner-friendly explanation"])
    if st.button("Generate Notes", type="primary", key="summarize"):
        if not source_text:
            st.warning("Upload a PDF or paste study material first.")
        else:
            show_result("Your Study Notes", f"Create {level.lower()} notes from the supplied material. Use headings, bullet points, key definitions, and important exam points. Do not add information not supported by the material.")

with tabs[1]:
    st.subheader("MCQ Question Generator")
    n_questions = st.slider("Number of questions", 5, 20, 10)
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard", "Mixed"])
    if st.button("Generate MCQs", type="primary", key="mcq"):
        if not source_text:
            st.warning("Upload a PDF or paste study material first.")
        else:
            show_result("Practice MCQs", f"Create {n_questions} multiple-choice questions at {difficulty} difficulty using only the supplied material. Give four options (A-D), mark the correct answer, and briefly explain why. Keep answers after each question.")

with tabs[2]:
    st.subheader("AI Doubt Solver")
    question = st.text_area("What would you like explained?", placeholder="Example: Explain the CIA triad with a simple example.")
    explain_level = st.selectbox("Explanation style", ["Simple beginner explanation", "Step-by-step explanation", "Exam-answer format"])
    if st.button("Solve My Doubt", type="primary", key="doubt"):
        if not question.strip():
            st.warning("Enter a question first.")
        else:
            show_result("Explanation", f"Answer this student question using a {explain_level.lower()}. If study material is supplied, prioritize it and distinguish any extra general explanation: {question}")

with tabs[3]:
    st.subheader("Flashcard Generator")
    n_cards = st.slider("Number of flashcards", 5, 25, 10)
    if st.button("Create Flashcards", type="primary", key="flashcards"):
        if not source_text:
            st.warning("Upload a PDF or paste study material first.")
        else:
            show_result("Your Flashcards", f"Create {n_cards} useful revision flashcards from the supplied material. Format each as **Q:** followed by **A:**. Focus on definitions, concepts, formulas, and key facts.")

with tabs[4]:
    st.subheader("Personal Study Planner")
    subjects = st.text_input("Subjects / topics", placeholder="Example: Python, DBMS, Cybersecurity")
    available_hours = st.number_input("Study hours available per day", min_value=1, max_value=12, value=3)
    days = st.number_input("Plan duration (days)", min_value=1, max_value=30, value=7)
    exam_date = st.date_input("Exam date (optional)")
    if st.button("Create My Study Plan", type="primary", key="planner"):
        if not subjects.strip():
            st.warning("Enter at least one subject or topic.")
        else:
            prompt = (
                f"Create a realistic {days}-day study timetable for these subjects: {subjects}. "
                f"The student has {available_hours} study hours per day. Exam date if relevant: {exam_date}. "
                "Use a table with day, time block, topic, activity, and short revision task. "
                "Include breaks and practice/revision time. Do not promise exam results."
            )
            show_result("Your Study Timetable", prompt)

with tabs[5]:
    st.subheader("About This Project")
    st.markdown("""
**Project:** Smart AI Study Assistant

**Purpose:** Help students work with their study material through summarization,
practice-question generation, doubt explanations, flashcards, and study planning.

**AI tool categories used:**
1. Large Language Model (Gemini) — creates explanations and learning content.
2. Document processing — extracts selectable text from uploaded PDF files.
3. Workflow integration — sends the selected task and extracted text to the AI model.

**Responsible AI and human verification**
- AI-generated answers can be incomplete or incorrect.
- Students should verify important facts, formulas, and answers with trusted course material.
- Do not upload confidential, personal, or sensitive documents.
- The app does not make academic decisions or guarantee marks.
- A human should review and correct generated content before submission.
- Scanned PDFs may not work because this starter version does not include OCR.
""")
    st.info("For the capstone demo, show one uploaded chapter, generate notes, create MCQs, and explain one doubt. Keep the human verification step visible.")

st.divider()
st.caption("Smart AI Study Assistant • Student capstone prototype")
