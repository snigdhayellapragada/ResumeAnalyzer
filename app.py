import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
import PyPDF2
import re
from datetime import datetime

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY not found. Add it to your `.env` file and restart the app.")
    st.stop()

client = genai.Client(api_key=api_key)


def extract_text_from_pdf(uploaded_file):
    try:
        reader = PyPDF2.PdfReader(uploaded_file)
        chunks = []
        for page in reader.pages:
            page_text = page.extract_text() or ""
            if page_text.strip():
                chunks.append(page_text.strip())
        return "\n\n".join(chunks).strip()
    except Exception:
        return ""


def analyze_resume(resume_text, job_description):
    prompt = f"""
You are an expert ATS resume analyzer.

Compare the resume with the job description.

Resume:
{resume_text}

Job Description:
{job_description}

Provide:

Match Score: __/100

Matching Skills:
- ...

Missing Skills:
- ...

Improvement Suggestions:
- ...
"""

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )

    return response.text


def _inject_styles():
    st.markdown(
        """
<style>
  .app-title { font-size: 2.0rem; font-weight: 750; letter-spacing: -0.02em; margin: 0.25rem 0 0.25rem 0; }
  .app-subtitle { color: rgba(255,255,255,0.72); font-size: 1.0rem; margin-bottom: 1.25rem; }

  /* Light mode fallback (Streamlit handles theming; this keeps it tasteful). */
  @media (prefers-color-scheme: light) {
    .app-subtitle { color: rgba(0,0,0,0.65); }
  }

  .card {
    border: 1px solid rgba(120,120,120,0.22);
    border-radius: 16px;
    padding: 16px 16px 12px 16px;
    background: linear-gradient(180deg, rgba(127,127,127,0.08), rgba(127,127,127,0.03));
  }
  .muted { color: rgba(255,255,255,0.70); }
  @media (prefers-color-scheme: light) { .muted { color: rgba(0,0,0,0.60); } }
  .small { font-size: 0.92rem; }

  /* Make primary button a bit more “product-y”. */
  div.stButton > button[kind="primary"] {
    border-radius: 999px;
    padding: 0.55rem 1.0rem;
    font-weight: 650;
  }

  /* Tighten spacing on metric blocks. */
  [data-testid="stMetric"] { padding: 0.25rem 0.25rem; }
  [data-testid="stMetricValue"] { font-size: 1.6rem; }

  /* Text area and uploader rounding. */
  textarea, input[type="text"] { border-radius: 12px !important; }
</style>
""",
        unsafe_allow_html=True,
    )


def _parse_analysis(text: str):
    """
    Best-effort parser for the model's plain-text output.
    Returns (score_int_or_none, matching_skills, missing_skills, suggestions).
    """
    if not text:
        return None, [], [], []

    score = None
    m = re.search(r"Match\s*Score\s*:\s*(\d{1,3})\s*/\s*100", text, flags=re.IGNORECASE)
    if m:
        try:
            score = max(0, min(100, int(m.group(1))))
        except ValueError:
            score = None

    def extract_bullets(section_name: str):
        pattern = rf"{re.escape(section_name)}\s*:\s*([\s\S]*?)(?:\n\s*\n|\n[A-Z][A-Za-z ]+\s*:|\Z)"
        m2 = re.search(pattern, text, flags=re.IGNORECASE)
        if not m2:
            return []
        block = m2.group(1).strip()
        items = []
        for line in block.splitlines():
            line = line.strip()
            if not line:
                continue
            line = re.sub(r"^[-*•]\s*", "", line).strip()
            if line and line != "...":
                items.append(line)
        return items

    matching = extract_bullets("Matching Skills")
    missing = extract_bullets("Missing Skills")
    suggestions = extract_bullets("Improvement Suggestions")

    return score, matching, missing, suggestions


# ================= UI =================

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
_inject_styles()

if "analysis_text" not in st.session_state:
    st.session_state.analysis_text = ""
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "job_description" not in st.session_state:
    st.session_state.job_description = ""

st.markdown('<div class="app-title">AI Resume Analyzer</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="app-subtitle">Upload a resume PDF, paste a job description, and get an ATS-style match score with concrete improvement suggestions.</div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.subheader("Settings")
    show_resume_preview = st.toggle("Show resume text preview", value=False)
    temperature_hint = st.caption("Tip: More specific job descriptions produce better skill gap feedback.")
    _ = temperature_hint

    st.divider()
    st.subheader("Job description helper")
    if st.button("Load example job description", use_container_width=True):
        try:
            with open("job_description.txt", "r", encoding="utf-8") as f:
                st.session_state.job_description = f.read()
        except Exception:
            st.warning("Couldn't load `job_description.txt`.")

tab_input, tab_results, tab_about = st.tabs(["Input", "Results", "About"])

with tab_input:
    left, right = st.columns([1, 1], vertical_alignment="top")

    with left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        uploaded_resume = st.file_uploader(
            "Resume (PDF)",
            type=["pdf"],
            help="Upload a PDF export of your resume for best results.",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if show_resume_preview and st.session_state.resume_text:
            with st.expander("Resume text preview", expanded=False):
                st.text(st.session_state.resume_text[:6000])

    with right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        job_description = st.text_area(
            "Job description",
            value=st.session_state.job_description,
            height=260,
            placeholder="Paste the job description here (requirements, responsibilities, tech stack, nice-to-haves).",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    analyze = st.button("Analyze", type="primary", use_container_width=True)

    if analyze:
        if not uploaded_resume:
            st.warning("Upload a resume PDF to analyze.")
        elif not job_description.strip():
            st.warning("Paste a job description to analyze against.")
        else:
            with st.spinner("Analyzing your resume against the job description..."):
                resume_text = extract_text_from_pdf(uploaded_resume)
                if not resume_text:
                    st.error("Couldn't extract text from the PDF. Try a text-based PDF (not scanned) or re-export it.")
                    st.stop()
                st.session_state.resume_text = resume_text
                st.session_state.job_description = job_description
                st.session_state.analysis_text = analyze_resume(resume_text, job_description)
            st.success("Analysis complete. Open the Results tab.")

with tab_results:
    if not st.session_state.analysis_text:
        st.info("Run an analysis from the Input tab to see results here.")
    else:
        score, matching, missing, suggestions = _parse_analysis(st.session_state.analysis_text)

        top_left, top_right = st.columns([1, 1], vertical_alignment="top")
        with top_left:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Match overview")
            if score is None:
                st.caption("Couldn't parse a numeric score from the model output; showing full results below.")
            else:
                st.metric("Match score", f"{score}/100")
                st.progress(score / 100.0)
                if score >= 80:
                    st.caption("Strong match. Focus on tailoring keywords and impact bullets.")
                elif score >= 60:
                    st.caption("Decent match. Address key missing skills and mirror the JD phrasing.")
                else:
                    st.caption("Low match. Consider a tighter role fit and a more targeted resume version.")
            st.markdown("</div>", unsafe_allow_html=True)

        with top_right:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Download")
            filename = f"resume-analysis-{datetime.now().strftime('%Y%m%d-%H%M%S')}.txt"
            st.download_button(
                "Download analysis (.txt)",
                data=st.session_state.analysis_text,
                file_name=filename,
                use_container_width=True,
            )
            st.caption("Tip: Keep this output and iterate your resume in small passes.")
            st.markdown("</div>", unsafe_allow_html=True)

        c1, c2, c3 = st.columns([1, 1, 1], vertical_alignment="top")
        with c1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Matching skills")
            if matching:
                st.write("\n".join([f"- {x}" for x in matching]))
            else:
                st.caption("No structured list found; see full output below.")
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Missing skills")
            if missing:
                st.write("\n".join([f"- {x}" for x in missing]))
            else:
                st.caption("No structured list found; see full output below.")
            st.markdown("</div>", unsafe_allow_html=True)

        with c3:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Suggestions")
            if suggestions:
                st.write("\n".join([f"- {x}" for x in suggestions]))
            else:
                st.caption("No structured list found; see full output below.")
            st.markdown("</div>", unsafe_allow_html=True)

        with st.expander("Full model output", expanded=True):
            st.write(st.session_state.analysis_text)

with tab_about:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("What this does")
    st.write(
        "This tool compares your resume text against a job description and returns a match score, keyword/skill alignment, "
        "and practical improvements you can apply to better pass ATS filters and recruiter screens."
    )
    st.subheader("Privacy note")
    st.write("Your resume text is sent to the configured model API for analysis. Avoid uploading highly sensitive documents.")
    st.markdown("</div>", unsafe_allow_html=True)
