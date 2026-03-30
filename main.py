import streamlit as st
from pypdf import PdfReader
import os
import google.generativeai as genai
from dotenv import load_dotenv


load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-3-flash-preview")


def read_pdf(uploaded_file):
    text = ""
    pdf_reader = PdfReader(uploaded_file)
    for page in pdf_reader.pages:
        text += page.extract_text()
    return text


def extract_skills(text):

    prompt = f"""
    Extract a list of technical and professional skills from the following text.
    
    Return ONLY a Python list like:
    ["python", "machine learning", "sql"]

    Text:
    {text}
    """

    response = model.generate_content(prompt)

    try:
        skills = eval(response.text.strip())
    except:
        skills = response.text

    return skills


def compare_skills(resume_skills, jd_skills):
    missing = [s for s in jd_skills if s not in resume_skills]
    matched = [s for s in jd_skills if s in resume_skills]
    return matched, missing


def calculate_match_score(matched, total):
    if total == 0:
        return 0
    return round((len(matched) / total) * 100, 2)


def call_llm(prompt):
    response = model.generate_content(prompt)
    return response.text


def agent(resume_text, jd_text):

    jd_skills = extract_skills(jd_text)
    resume_skills = extract_skills(resume_text)

    matched, missing = compare_skills(resume_skills, jd_skills)
    score = calculate_match_score(matched, len(jd_skills))

    prompt = f"""
    You are a career assistant AI.

    Resume Skills: {resume_skills}
    Job Description Skills: {jd_skills}
    Missing Skills: {missing}
    Match Score: {score}%

    Give clear, practical suggestions to improve the resume.
    """

    suggestions = call_llm(prompt)

    return resume_skills, jd_skills, matched, missing, score, suggestions

st.set_page_config(page_title="Job Assistant Agent", layout="centered")

st.title("🤖 Job Application Assistant (Agentic AI)")

uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
jd_text = st.text_area("Paste Job Description")

if st.button("Analyze Resume"):

    if uploaded_file is not None and jd_text:

        with st.spinner("Analyzing..."):

            resume_text = read_pdf(uploaded_file)

            resume_skills, jd_skills, matched, missing, score, suggestions = agent(resume_text, jd_text)

        st.subheader("📊 Results")

        st.write("**Resume Skills:**", resume_skills)
        st.write("**Job Skills:**", jd_skills)
        st.write("**Matched Skills:**", matched)
        st.write("**Missing Skills:**", missing)
        st.write("**Match Score:**", str(score) + "%")

        st.subheader("💡 Suggestions")
        st.write(suggestions)

    else:
        st.warning("Please upload a resume and enter job description.")