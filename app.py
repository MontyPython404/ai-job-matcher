import json
import os
import csv
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

st.set_page_config(page_title="AI Job Matcher", layout="wide")
st.title("AI Job Matcher")

CSV_FILE = "saved_jobs.csv"

job_title = st.text_input("Job Title")
company_name = st.text_input("Company Name")
job_url = st.text_input("Job URL")
job_status = st.selectbox(
    "Application Status",
    ["New", "Applied", "Interviewing", "Rejected", "Offer", "On Hold"],
    index=0
)
job_description = st.text_area("Paste Job Description", height=280)

my_skills = {
    "sql": 12,
    "python": 10,
    "aws": 10,
    "data modeling": 10,
    "etl": 10,
    "data pipelines": 10,
    "redshift": 10,
    "quicksight": 9,
    "dashboard": 9,
    "kpi": 9,
    "analytics": 9,
    "airflow": 8,
    "dbt": 8,
    "snowflake": 8,
    "postgresql": 7,
    "lambda": 8,
    "step functions": 8,
    "s3": 8,
    "sns": 7,
    "cloudwatch": 7,
    "power bi": 7,
    "tableau": 7,
    "reporting": 8,
    "data visualization": 8,
    "machine learning": 6,
    "nlp": 6,
    "anomaly detection": 7,
    "forecasting": 7,
    "a/b testing": 6,
    "llm": 6,
    "generative ai": 6
}

aliases = {
    "aws": ["amazon web services"],
    "sql": ["structured query language"],
    "llm": ["large language model", "gpt"],
    "etl": ["data pipeline", "data processing"],
    "dashboard": ["report", "visualization"]
}

candidate_profile = """
Candidate profile:
- Name: Moneel
- 7+ years of experience in BI / Data / Analytics Engineering
- Most recent experience at Amazon
- Strong in SQL, Python, AWS, ETL, dashboards, analytics engineering
- Experience with Redshift, QuickSight, Power BI, Tableau, Airflow, dbt, Snowflake
- Some ML/NLP exposure
- Strong stakeholder collaboration and business-facing analytics experience
"""

resume_bullets = [
    "Built and maintained Redshift-based transformation pipelines to power operational reporting, consolidating 11 jobs into a single optimized workflow and reducing execution time from 1 hour to 10 minutes.",
    "Automated legacy Excel-based reporting processes using Python and AWS Step Functions, reducing manual workload by 70% and improving reporting consistency.",
    "Designed and launched QuickSight dashboards to visualize revenue and performance trends for finance and product stakeholders.",
    "Diagnosed and resolved data quality issues in legacy ETL pipelines, improving reliability for high-priority business reporting.",
    "Defined and standardized key KPIs in partnership with finance and product teams, improving clarity and consistency in reporting.",
    "Developed advanced SQL diagnostics and validation scripts to investigate anomalies and accelerate root cause identification.",
    "Implemented KPI alerting frameworks using SNS and CloudWatch to provide proactive visibility to operations and leadership.",
    "Developed structured text analytics workflows leveraging AWS Comprehend to identify trends in employee feedback and operational sentiment.",
    "Led A/B testing design and statistical validation to evaluate feature releases and support data-driven decisions.",
    "Designed interactive executive dashboards with drill-down capabilities to analyze churn and product performance."
]


def rule_based_score(text: str):
    score = 0
    matched = []
    missing = []

    for skill, weight in my_skills.items():
        found = False

        if skill in text:
            found = True
        elif skill in aliases:
            for alt in aliases[skill]:
                if alt in text:
                    found = True
                    break

        if found:
            score += weight
            matched.append(skill)
        else:
            missing.append(skill)

    return score, matched, missing


def ai_analysis(job_description: str):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"""
You are an expert career copilot for a senior data/analytics engineer.

{candidate_profile}

Analyze the following job description.

Return ONLY valid JSON.
Do not include markdown.
Do not include any explanation outside JSON.

Use exactly this structure:
{{
  "role_type": "string",
  "summary": "string",
  "top_required_skills": ["skill1", "skill2"],
  "fit_strengths": ["strength1", "strength2"],
  "likely_gaps": ["gap1", "gap2"],
  "apply_recommendation": "string"
}}

Job description:
{job_description}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "You are a precise JSON generator."},
            {"role": "user", "content": prompt}
        ]
    )

    return json.loads(response.choices[0].message.content)


def generate_recruiter_message(job_description: str, analysis_result: dict, job_title: str, company_name: str):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"""
You are writing a short LinkedIn message to a recruiter or hiring manager.

Write a concise, professional message.
Tone: confident, warm, direct, not pushy.
Length: 120-180 words max.
Do not use bullet points.
Do not exaggerate or invent experience.

{candidate_profile}

Job title: {job_title}
Company: {company_name}

Job analysis:
- Role type: {analysis_result.get("role_type", "")}
- Summary: {analysis_result.get("summary", "")}
- Fit strengths: {analysis_result.get("fit_strengths", [])}

Job description:
{job_description}

Write a message that:
1. Mentions the role and company
2. Explains why it stood out
3. Highlights the candidate's most relevant background
4. Ends with a simple ask to connect / learn more
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You write excellent recruiter outreach messages."},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content.strip()


def suggest_resume_focus(job_description: str, analysis_result: dict):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"""
You are helping tailor a resume for a job application.

{candidate_profile}

Available resume bullets:
{json.dumps(resume_bullets, indent=2)}

Job analysis:
{json.dumps(analysis_result, indent=2)}

Job description:
{job_description}

Return ONLY valid JSON with this exact structure:
{{
  "resume_focus": "short string describing the best positioning for this role",
  "top_keywords_to_include": ["keyword1", "keyword2", "keyword3"],
  "recommended_bullets": ["bullet1", "bullet2", "bullet3"],
  "risks_to_address": ["risk1", "risk2"]
}}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "You are a precise resume tailoring assistant."},
            {"role": "user", "content": prompt}
        ]
    )

    return json.loads(response.choices[0].message.content)


def load_saved_jobs():
    if os.path.isfile(CSV_FILE):
        try:
            return pd.read_csv(CSV_FILE)
        except Exception as e:
            st.warning(f"Could not read saved CSV cleanly: {e}")
            return pd.DataFrame()
    return pd.DataFrame()


def is_duplicate(job_title: str, company_name: str, job_url: str):
    if not os.path.isfile(CSV_FILE):
        return False

    try:
        df = pd.read_csv(CSV_FILE)
    except Exception:
        return False

    if df.empty:
        return False

    title_val = (job_title or "").strip().lower()
    company_val = (company_name or "").strip().lower()
    url_val = (job_url or "").strip().lower()

    for _, row in df.iterrows():
        existing_title = str(row.get("job_title", "")).strip().lower()
        existing_company = str(row.get("company_name", "")).strip().lower()
        existing_url = str(row.get("job_url", "")).strip().lower()

        if url_val and existing_url and url_val == existing_url:
            return True

        if title_val == existing_title and company_val == existing_company and title_val and company_val:
            return True

    return False


def save_to_csv(saved_data: dict):
    file_exists = os.path.isfile(CSV_FILE)

    with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "saved_at",
                "job_title",
                "company_name",
                "job_url",
                "job_status",
                "job_description",
                "rule_score",
                "matched_skills",
                "missing_skills",
                "ai_role_type",
                "ai_summary",
                "top_required_skills",
                "fit_strengths",
                "likely_gaps",
                "apply_recommendation",
                "recruiter_message",
                "resume_focus",
                "top_keywords_to_include",
                "recommended_bullets",
                "risks_to_address"
            ])

        writer.writerow([
            datetime.now().isoformat(),
            saved_data["job_title"],
            saved_data["company_name"],
            saved_data["job_url"],
            saved_data["job_status"],
            saved_data["job_description"],
            saved_data["score"],
            ", ".join(saved_data["matched"]),
            ", ".join(saved_data["missing"]),
            saved_data["analysis_result"].get("role_type", ""),
            saved_data["analysis_result"].get("summary", ""),
            ", ".join(saved_data["analysis_result"].get("top_required_skills", [])),
            ", ".join(saved_data["analysis_result"].get("fit_strengths", [])),
            ", ".join(saved_data["analysis_result"].get("likely_gaps", [])),
            saved_data["analysis_result"].get("apply_recommendation", ""),
            saved_data["recruiter_message"],
            saved_data["resume_result"].get("resume_focus", ""),
            ", ".join(saved_data["resume_result"].get("top_keywords_to_include", [])),
            " || ".join(saved_data["resume_result"].get("recommended_bullets", [])),
            ", ".join(saved_data["resume_result"].get("risks_to_address", []))
        ])


if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "saved_data" not in st.session_state:
    st.session_state.saved_data = None


if st.button("Analyze Job"):
    if not job_description.strip():
        st.warning("Please paste a job description first.")
    else:
        text = job_description.lower()
        score, matched, missing = rule_based_score(text)

        with st.spinner("Running AI analysis..."):
            analysis_result = ai_analysis(job_description)

        with st.spinner("Generating recruiter message..."):
            recruiter_message = generate_recruiter_message(
                job_description,
                analysis_result,
                job_title,
                company_name
            )

        with st.spinner("Suggesting resume focus..."):
            resume_result = suggest_resume_focus(job_description, analysis_result)

        st.session_state.saved_data = {
            "job_title": job_title,
            "company_name": company_name,
            "job_url": job_url,
            "job_status": job_status,
            "job_description": job_description,
            "score": score,
            "matched": matched,
            "missing": missing,
            "analysis_result": analysis_result,
            "recruiter_message": recruiter_message,
            "resume_result": resume_result
        }
        st.session_state.analysis_done = True


if st.session_state.analysis_done and st.session_state.saved_data:
    data = st.session_state.saved_data
    result = data["analysis_result"]
    resume_result = data["resume_result"]

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Job Details")
        st.write(f"**Title:** {data['job_title'] or 'Not provided'}")
        st.write(f"**Company:** {data['company_name'] or 'Not provided'}")
        st.write(f"**URL:** {data['job_url'] or 'Not provided'}")
        st.write(f"**Status:** {data['job_status']}")

    with col2:
        st.subheader("Fit Snapshot")
        st.metric("Rule Score", data["score"])
        st.write(f"**AI Role Type:** {result.get('role_type', 'Unknown')}")

        if data["score"] >= 80:
            st.success("🔥 Strong match — you should definitely apply")
            st.caption("🎧 This is how I feel about this score…")
            if os.path.isfile("assets/great-success-borat.mp3"):
                st.audio("assets/great-success-borat.mp3")
        else:
            st.error("🚫 Weak match — probably skip")
            st.caption("😂 Press play… you'll understand.")
            if os.path.isfile("assets/faaah.mp3"):
                st.audio("assets/faaah.mp3")

    st.subheader("Matched Skills")
    st.write(data["matched"] if data["matched"] else "None")

    st.subheader("Missing Skills")
    st.write(data["missing"] if data["missing"] else "None")

    st.subheader("AI Summary")
    st.write(result.get("summary", ""))

    st.subheader("Top Required Skills")
    st.write(result.get("top_required_skills", []))

    st.subheader("Your Fit Strengths")
    st.write(result.get("fit_strengths", []))

    st.subheader("Likely Gaps")
    st.write(result.get("likely_gaps", []))

    st.subheader("Apply Recommendation")
    st.write(result.get("apply_recommendation", ""))

    st.subheader("Recruiter / Hiring Manager Message")
    st.code(data["recruiter_message"], language="markdown")

    st.subheader("Best Resume Focus")
    st.write(resume_result.get("resume_focus", ""))

    st.subheader("Top Keywords to Include")
    st.write(resume_result.get("top_keywords_to_include", []))

    st.subheader("Recommended Resume Bullets")
    st.write(resume_result.get("recommended_bullets", []))

    st.subheader("Risks to Address")
    st.write(resume_result.get("risks_to_address", []))

    if st.button("Save This Job to CSV"):
        if is_duplicate(data["job_title"], data["company_name"], data["job_url"]):
            st.warning("This job already exists in your saved list.")
        else:
            save_to_csv(data)
            st.success(f"Saved to {CSV_FILE}")


st.divider()
st.subheader("Saved Jobs")

saved_jobs_df = load_saved_jobs()

if saved_jobs_df.empty:
    st.info("No saved jobs yet.")
else:
    display_columns = [
        "saved_at",
        "job_title",
        "company_name",
        "job_status",
        "rule_score",
        "ai_role_type",
        "apply_recommendation"
    ]

    available_columns = [col for col in display_columns if col in saved_jobs_df.columns]
    st.dataframe(saved_jobs_df[available_columns], use_container_width=True)