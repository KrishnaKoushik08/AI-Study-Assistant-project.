import re
from io import BytesIO
import streamlit as st
from pypdf import PdfReader

st.set_page_config(page_title="Smart AI Study Assistant", page_icon="📚", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.8rem;}
.hero {padding: 1.5rem; border-radius: 18px; background: linear-gradient(115deg,#283593,#6a1b9a); color:white; margin-bottom:1rem;}
.hero h1 {color:white;} .hero p {color:#f1edff;}
</style>
""", unsafe_allow_html=True)

def clean(text):
    return re.sub(r"\s+", " ", text or "").strip()

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean(text)) if len(s.strip()) >= 25]

def read_pdf(file):
    reader = PdfReader(BytesIO(file.getvalue()))
    return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip(), len(reader.pages)

def summary(text, count):
    items = sentences(text)
    if not items:
        return "Not enough selectable text. Try a text-based PDF or paste your notes."
    if len(items) <= count:
        selected = items
    else:
        indexes = sorted({round(i * (len(items)-1)/(count-1)) for i in range(count)})
        selected = [items[i] for i in indexes]
    return "\n".join(f"- {s}" for s in selected)

def mcqs(text, count):
    items = sentences(text)
    if not items:
        return "Not enough text found. Add more notes first."
    output = []
    for i in range(count):
        sentence = items[i % len(items)]
        words = re.findall(r"\b[A-Za-z][A-Za-z0-9_-]{3,}\b", sentence)
        answer = max(words, key=len) if words else "main concept"
        blanked = re.sub(re.escape(answer), "________", sentence, count=1, flags=re.I)
        output.append(
            f"**Q{i+1}.** Complete the statement: {blanked}\n\n"
            f"A. {answer}\n\nB. an unrelated concept\n\nC. a different process\n\nD. none of these\n\n"
            f"**Demo answer:** A. {answer}"
        )
    return "\n\n---\n\n".join(output)

def flashcards(text, count):
    items = sentences(text)
    if not items:
        return "Not enough text found. Add more notes first."
    cards = []
    for i in range(count):
        sentence = items[i % len(items)]
        words = re.findall(r"\b[A-Za-z][A-Za-z0-9_-]{3,}\b", sentence)
        keyword = max(words, key=len) if words else "key idea"
        cards.append(f"**Card {i+1} — Front:** What does the material say about **{keyword}**?\n\n**Back:** {sentence}")
    return "\n\n---\n\n".join(cards)

def doubt_result(question, text):
    if not question.strip():
        return "Enter a question first."
    terms = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", question)]
    matches = []
    for sentence in sentences(text):
        score = sum(term in sentence.lower() for term in terms)
        if score:
            matches.append((score, sentence))
    matches.sort(key=lambda x: x[0], reverse=True)
    if matches:
        return "### Matching passages from your material\n" + "\n".join(f"- {s}" for _, s in matches[:3]) + "\n\nThese are keyword matches, not an AI explanation. Verify the interpretation in your notes."
    return (
        "### Demo response\nThis version does not connect to a language model, so it cannot reliably explain an arbitrary question yet. "
        "For the capstone demonstration, explain that a supervised LLM integration is a planned enhancement.\n\n"
        f"**Your question:** {question}"
    )

def study_plan(subjects, hours, days):
    names = [x.strip() for x in re.split(r"[,;\n]", subjects) if x.strip()]
    if not names:
        return "Enter at least one subject."
    rows = ["| Day | Session 1 | Session 2 | Review |", "|---|---|---|---|"]
    for day in range(days):
        a = names[(2*day) % len(names)]
        b = names[(2*day+1) % len(names)]
        c = names[day % len(names)]
        rows.append(f"| {day+1} | {a} ({hours/3:.1f}h) | {b} ({hours/3:.1f}h) | {c} practice ({hours/3:.1f}h) |")
    return "\n".join(rows) + "\n\nTake short breaks between study blocks."

st.markdown("""
<div class="hero">
<h1>📚 Smart AI Study Assistant</h1>
<p>Understand study material, practise questions, and plan your learning.</p>
</div>
""", unsafe_allow_html=True)

st.info("DEMO MODE — No API key required. Notes, MCQs and flashcards use local text-processing rules, not a generative AI model. Doubt solving shows matching passages or a labelled sample response.")

with st.sidebar:
    st.title("⚙️ Study Workspace")
    st.caption("Upload a text-based PDF or paste notes.")
    uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
    pasted = st.text_area("Or paste study material", height=180, placeholder="Paste your notes here...")
    text = pasted.strip()
    if uploaded:
        try:
            pdf_text, pages = read_pdf(uploaded)
            if pdf_text:
                text = pdf_text
                st.success(f"Read {pages} PDF page(s).")
            else:
                st.warning("No selectable text found. This may be a scanned PDF; paste its text instead.")
        except Exception as error:
            st.error(f"Could not read PDF: {error}")
    st.divider()
    st.success("Offline Demo Mode active")
    st.caption("No API key or Secrets configuration is needed.")

a, b, c = st.columns(3)
a.metric("Study tools", "6")
b.metric("Material", "PDF / Text")
c.metric("Mode", "Offline demo")
if text:
    st.caption(f"Loaded approximately {len(text.split())} words.")
else:
    st.warning("Upload a PDF or paste notes in the sidebar to use material-based tools.")

tabs = st.tabs(["📝 Summarizer", "❓ MCQ Generator", "💬 Doubt Solver", "🗂️ Flashcards", "📅 Study Planner", "ℹ️ About"])

with tabs[0]:
    st.subheader("Notes Summarizer")
    st.caption("Demo method: selects representative sentences from your material.")
    n = st.slider("Number of key points", 3, 12, 6)
    if st.button("Create Demo Summary", type="primary"):
        if text:
            st.markdown("### Extractive summary")
            st.markdown(summary(text, n))
            st.caption("Demo output — verify against the original material.")
        else:
            st.warning("Upload a PDF or paste notes first.")

with tabs[1]:
    st.subheader("MCQ Practice Generator")
    st.caption("Demo method: creates fill-in-the-blank questions from sentences in your notes.")
    n = st.slider("Number of questions", 3, 15, 5)
    if st.button("Create Demo MCQs", type="primary"):
        if text:
            st.markdown(mcqs(text, n))
            st.caption("Rule-based practice examples, not expert-written exam questions.")
        else:
            st.warning("Upload a PDF or paste notes first.")

with tabs[2]:
    st.subheader("Doubt Solver")
    question = st.text_area("Enter your doubt", placeholder="Example: What does this topic mean?")
    if st.button("Check My Doubt", type="primary"):
        st.markdown(doubt_result(question, text))
    st.caption("A real AI explanation requires an approved, configured language-model connection.")

with tabs[3]:
    st.subheader("Flashcard Generator")
    st.caption("Demo method: turns sentences from your material into simple review cards.")
    n = st.slider("Number of flashcards", 3, 15, 5)
    if st.button("Create Demo Flashcards", type="primary"):
        if text:
            st.markdown(flashcards(text, n))
            st.caption("Rule-based demo cards. Review their wording.")
        else:
            st.warning("Upload a PDF or paste notes first.")

with tabs[4]:
    st.subheader("Study Planner")
    subjects = st.text_input("Subjects or topics", placeholder="Python, DBMS, Cybersecurity")
    hours = st.number_input("Study hours per day", min_value=1, max_value=12, value=3)
    days = st.number_input("Plan duration in days", min_value=1, max_value=30, value=7)
    if st.button("Create Study Plan", type="primary"):
        if subjects.strip():
            st.markdown(study_plan(subjects, hours, days))
            st.caption("Simple timetable template. Adjust it to your classes and deadlines.")
        else:
            st.warning("Enter at least one subject.")

with tabs[5]:
    st.subheader("About This Project")
    st.markdown("""
**Project:** Smart AI Study Assistant  
**Current build:** Offline demonstration prototype.

**Implemented components**
1. PDF text extraction using `pypdf`.
2. Extractive notes summary using local text-processing rules.
3. Rule-based fill-in-the-blank practice questions.
4. Flashcard prompts based on source sentences.
5. Keyword-based matching of doubt questions to source passages.
6. Rule-based study timetable.

**Responsible AI and limitations**
- This build does not call Gemini or another LLM.
- Outputs are rule-based demonstrations and must not be described as AI-generated.
- Summaries may miss context; questions and flashcards may be simplistic.
- Keyword matching is not semantic understanding.
- Scanned PDFs are not OCR-processed.
- Verify content against trusted course material.
- Do not upload private or confidential documents.

**Next capstone enhancement:** Add an approved LLM integration and compare its outputs with this transparent baseline.
""")
    st.success("Human verification is required before using or submitting generated study content.")

st.divider()
st.caption("Smart AI Study Assistant • Offline Demo Prototype")
