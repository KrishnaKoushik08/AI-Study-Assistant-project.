# Smart AI Study Assistant

An AI-powered study helper built with Python, Streamlit, PDF text extraction, and the Google Gemini API.

## Features
- PDF upload and text extraction
- AI notes summarizer
- MCQ generator
- Doubt solver
- Flashcard generator
- Study timetable generator
- Responsible AI and human-verification guidance

## Requirements
- Python 3.10+
- A Gemini API key from Google AI Studio
- Internet connection for Gemini API requests

## Run locally

1. Download or clone this repository.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create `.streamlit/secrets.toml` with:

   ```toml
   GOOGLE_API_KEY = "paste_your_own_key_here"
   GEMINI_MODEL = "gemini-3.8-flash"
   ```

5. Start the app:

   ```bash
   streamlit run app.py
   ```

Never commit `.streamlit/secrets.toml`, `.env`, or an API key to GitHub.

## Deploy on Streamlit Community Cloud

1. Push the project files to your GitHub repository.
2. Sign in to Streamlit Community Cloud and create an app from that repository.
3. Set the main file path to `app.py`.
4. In the app's Secrets settings, add:

   ```toml
   GOOGLE_API_KEY = "your_key"
   GEMINI_MODEL = "gemini-3.8-flash"
   ```

5. Deploy and wait for the build to finish.

## Responsible AI
Gemini output may be inaccurate or incomplete. Verify generated notes, questions, explanations, and plans against trusted course materials. Do not upload confidential or sensitive documents. Scanned PDFs are not OCR-processed in this starter version.
