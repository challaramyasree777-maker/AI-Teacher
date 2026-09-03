# TeachAI

TeachAI is a Streamlit-powered personal AI teacher. It creates interactive lessons tailored to a learner's topic, level, language, available time, and learning goal. During a lesson, it explains concepts, asks questions, evaluates answers, adapts explanations when needed, and finishes with a quiz and learning report.

## Features

- Personalized lessons with exactly four teaching segments
- Beginner, Intermediate, and Advanced learning levels
- English, Hindi, and Hinglish teaching modes
- Optional source material from PDF, DOCX, PPTX, TXT, or Markdown files
- Local document search using ChromaDB and Sentence Transformers
- Answer evaluation with scores, feedback, analogies, and examples
- Adaptive explanations for partially correct answers or misconceptions
- Text-to-speech teacher audio through gTTS
- Follow-up questions during a lesson
- Final quiz and learning report with strengths, weak areas, misconceptions, and a recommended next topic
- Prepared lesson preview for testing the interface without making an AI request

## How It Works

1. Enter a topic and learning goal, or upload learning material.
2. Choose the learner level, teaching language, and available time.
3. TeachAI extracts and indexes uploaded material locally when provided.
4. Gemini generates a four-part lesson using the topic and relevant source material.
5. Answer questions as you move through the lesson. TeachAI evaluates and adapts the explanation when necessary.
6. Complete the final quiz to generate a learning report.

## Requirements

- Python 3.10 or newer
- A Google Gemini API key
- Internet access for Gemini requests and gTTS audio generation

The `sentence-transformers` package downloads the `all-MiniLM-L6-v2` embedding model the first time the app starts. ChromaDB stores its local data in `chroma_db/`.

## Installation

Create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Do not commit `.env` or share the API key. The application loads this value through `python-dotenv`.

## Run the App

From the project root, with the virtual environment activated, run:

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

To explore the interface without calling Gemini, open the app and select **Preview a prepared lesson**.

## Project Structure

```text
app.py          Streamlit interface and lesson workflow
ai_teacher.py   Gemini prompts and AI response handling
rag.py          Document chunking, embeddings, and ChromaDB search
pdf_utils.py    PDF text extraction with PyMuPDF
requirements.txt Python dependencies
uploads/        Local upload workspace, if used
chroma_db/      Local ChromaDB data, generated at runtime
```

## Supported Uploads

The optional learning-material uploader accepts:

- PDF
- DOCX
- PPTX
- TXT
- Markdown (`.md`)

Uploaded content is extracted, split into chunks, embedded locally, and searched for relevant context before the lesson is generated. The local database is ignored by Git and can be removed when you want to clear stored material.

## Troubleshooting

- **Missing API key:** Confirm that `.env` is in the same directory as `app.py` and contains `GEMINI_API_KEY`.
- **No audio:** gTTS requires an internet connection and may be unavailable when network access is restricted.
- **Slow first launch:** Sentence Transformers may be downloading its embedding model for the first time.
- **Stale uploaded material:** Delete the local `chroma_db/` directory and restart the app to clear the document index.
- **Invalid AI response:** Try a simpler topic or retry the lesson generation. Gemini responses are expected to be JSON.

## Security Notes

Keep API keys private. The project ignores `.env`, `venv/`, uploaded files, Python caches, and the local ChromaDB database by default.
