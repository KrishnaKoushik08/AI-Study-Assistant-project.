# Smart AI Study Assistant — Demo Mode

A Streamlit capstone prototype that demonstrates study-support workflows without an API key.

## Features
- Upload a text-based PDF and extract its text
- Paste study notes
- Create an extractive summary from representative sentences
- Create rule-based fill-in-the-blank practice questions
- Create flashcard prompts from source sentences
- Match doubt questions to relevant source passages using keywords
- Create a basic study timetable

## Demo Mode disclosure
This version does **not** call Gemini or another LLM. Outputs use local text-processing rules and are clearly labelled as demo outputs. The doubt solver does not provide genuine AI reasoning. Do not present these outputs as generative-AI results.

## Run locally
Requires Python 3.10 or newer.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
- Repository: your GitHub repository
- Branch: `main`
- Main file path: `app.py`
- Requirements file: `requirements.txt`

No Secrets or API key are required for Demo Mode.

## Capstone categories
- Document processing: PDF text extraction with pypdf
- Workflow/application integration: Streamlit connects uploads, text processing, and study tools
- Text-processing baseline: local rule-based extraction and matching

A future approved LLM integration can be evaluated against this baseline. Clearly document which components use an LLM and which do not.

## Responsible use and limitations
- Extractive summaries may miss context.
- Rule-based questions and flashcards can be simplistic.
- Keyword matching is not semantic understanding.
- Scanned PDFs are not OCR-processed.
- Verify results against trusted study materials.
- Do not upload private or confidential documents.
