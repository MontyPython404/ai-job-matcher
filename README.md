# AI Job Matcher

AI Job Matcher is a lightweight job search copilot that helps you evaluate roles faster and apply more intentionally.

It analyzes pasted job descriptions, scores them against your background, generates recruiter outreach, suggests resume focus areas, and optionally saves jobs to a CSV-based tracker.

## What it does

- Scores a job using a rule-based skill match
- Uses AI to classify the role and summarize it
- Extracts top required skills
- Highlights likely strengths and gaps
- Generates a recruiter / hiring manager message
- Suggests resume focus and bullets to emphasize
- Lets you save jobs locally to CSV
- Displays saved jobs in the app
- Adds fun audio feedback based on fit score

## Why I built it

I wanted something more useful than a basic job tracker.

Most job searching tools either:
- make you paste and track everything manually, or
- focus only on mass applications

I wanted a tool that helps with the actual hard parts:
- deciding if a role is worth applying to
- understanding how well it fits
- tailoring outreach quickly
- building a reusable application workflow

## Tech stack

- Python
- Streamlit
- OpenAI API
- Pandas
- CSV storage 

## Features

### 1. Rule-based fit scoring
The app checks the job description against a weighted skill dictionary based on my real background.

### 2. AI job analysis
The app uses an LLM to:
- identify the role type
- summarize the opportunity
- extract required skills
- explain likely fit strengths and gaps
- recommend whether it is worth applying

### 3. Recruiter message generation
Creates a concise, tailored outreach message based on the role and fit analysis.

### 4. Resume focus suggestions
Suggests:
- how to position your experience
- top keywords to include
- resume bullets to emphasize
- risks to address before applying

### 5. Optional saving
Jobs can be saved into a CSV file for a zero-cost workflow.
This keeps the tool lightweight and accessible, while leaving room to extend storage later to:
- Google Sheets
- SQLite
- a local database

## Sound logic

For a bit of fun:
- score >= 80 → success sound
- score < 80 → fail sound

This is intentionally playful and makes the demo more memorable.

## Screenshot ideas


- main analysis screen
### Job Analysis
![Job Analysis](screenshots/main.png)

- recruiter message output
### Analyzed Jobs
![Analyzed Jobs](screenshots/analyzed_jobs_page.png)

- saved jobs table
### Saved Jobs
![Saved Jobs](screenshots/saved_jobs_view.png)

## Project structure

```bash
ai-job-matcher/
├── app.py
├── README.md
├── saved_jobs.csv
├── .env
├── assets/
│   ├── great-success-borat.mp3
│   └── faaah.mp3
└── venv/