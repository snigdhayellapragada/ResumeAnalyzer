import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
import PyPDF2

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("API key not found. Check your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)


def extract_text_from_pdf(uploaded_file):
    text = ""
    reader = PyPDF2.PdfReader(uploaded_file)
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text() + "\n"
    return text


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


# ================= UI =================

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄")

st.title("📄 AI Resume Analyzer")
st.write("Upload your resume and paste the job description to get ATS analysis.")

uploaded_resume = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
job_description = st.text_area("Paste Job Description Here")

if st.button("Analyze Resume"):
    if not uploaded_resume:
        st.warning("Please upload a resume.")
    elif not job_description.strip():
        st.warning("Please paste a job description.")
    else:
        with st.spinner("Analyzing..."):
            resume_text = extract_text_from_pdf(uploaded_resume)
            result = analyze_resume(resume_text, job_description)

        st.success("Analysis Complete!")
        st.subheader("📊 Results")
        st.write(result)
