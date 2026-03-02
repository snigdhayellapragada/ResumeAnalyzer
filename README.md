# AI Resume Analyzer

An ATS-style resume analyzer powered by Google Gemini. Upload your resume PDF, paste a job description, and get a match score, skill gap analysis, and concrete improvement suggestions.

## Features

- Match score out of 100
- Matching and missing skills breakdown
- Improvement suggestions
- Download analysis as `.txt`

## Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/YOUR_USERNAME/llm-resume-analyzer.git
   cd llm-resume-analyzer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Add your Gemini API key**

   Create a `.env` file in the project root:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```
   Get a free key at [Google AI Studio](https://aistudio.google.com/app/apikey).

## Usage

There are two versions of the app:

### `main.py` — Simple UI

A clean, minimal interface. Best for quick use.

```bash
streamlit run main.py
```

### `app.py` — Enhanced UI

A full-featured interface with:
- Tabbed layout (Input / Results / About)
- Sidebar with settings and example job description loader
- Visual match score with progress bar
- Structured skill cards
- Download button for analysis output

```bash
streamlit run app.py
```

## Project Structure

```
llm_resume_analyzer/
├── main.py               # Simple UI
├── app.py                # Enhanced UI
├── job_description.txt   # Example job description (used by app.py sidebar)
├── requirements.txt
└── .env                  # Not committed — add your API key here
```

## Tech Stack

- [Streamlit](https://streamlit.io/) — UI framework
- [Google Gemini](https://deepmind.google/technologies/gemini/) — LLM backend (`gemini-2.0-flash`)
- [PyPDF2](https://pypdf2.readthedocs.io/) — PDF text extraction
- [python-dotenv](https://pypi.org/project/python-dotenv/) — Environment variable management
