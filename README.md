Joveo Talent Market Scout Agent

An AI-powered talent market research assistant built using LangGraph, LangChain, Google Gemini, Adzuna API, and Streamlit.

Joveo Talent Market Scout helps recruiters understand hiring markets by collecting real job postings, analysing in-demand skills, reviewing salary information, identifying top employers, and generating actionable talent market insights.

Project Overview

Joveo Talent Market Scout is an AI agent designed to analyse job markets based on a requested job role, location, experience level, and employment type.

It follows a multi-step agent workflow to understand hiring requirements, ask clarifying questions, plan job searches, retrieve real job postings, analyse market trends, and generate structured reports.

Key Features

- AI-Powered Intake: Understands job roles, locations, experience levels, and hiring requirements.
- Human-in-the-Loop: Asks clarification questions when important information is missing.
- Intelligent Search Planning: Generates relevant job titles and search keywords.
- Real Job Data: Retrieves job postings using the Adzuna Jobs API.
- Duplicate Removal: Removes duplicate job postings using unique job IDs.
- Search Expansion: Broadens searches when insufficient job postings are found, with a maximum of two retries.
- Market Analysis: Identifies in-demand skills and top employers.
- Salary Analysis: Calculates salary statistics using available salary information.
- Hiring Outlook: Provides insights into market competitiveness based on collected postings.
- Structured Reports: Uses Pydantic models to validate report outputs.
- Report Downloads: Generates downloadable JSON and Markdown reports.

Technology Stack

Technology| Purpose
Python| Core programming language
LangGraph| Agent workflow orchestration
LangChain| LLM and tool integration
Google Gemini| AI-powered analysis
Adzuna API| Real job posting data
Pydantic| Structured output validation
Streamlit| Interactive user interface

Project Structure

Joveo-Talent-Market-Scout/
│
├── app.py
├── graph.py
├── state.py
├── analysis.py
├── schemas.py
├── tools.py
├── prompts.py
│
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
└── samples/
    ├── sample_report.json
    └── sample_report.md

Note: The ".env" file contains private API credentials. It must remain local and must never be uploaded to GitHub.

Installation and Setup

1. Clone the Repository

git clone https://github.com/sathwikr010-svg/Joveo-Talent-Market-Scout.git
cd Joveo-Talent-Market-Scout

2. Create a Virtual Environment

python -m venv .venv

Activate it on Windows:

.venv\Scripts\activate

3. Install Dependencies

pip install -r requirements.txt

4. Configure Environment Variables

Create a ".env" file in the project root using ".env.example" as a template.

Add your API credentials:

GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
ADZUNA_COUNTRY=in

Never upload or share your actual API credentials.

5. Run the Application

streamlit run app.py

The Streamlit application will open in your browser.

Example Usage

Sample Hiring Request

- Job Role: Data Analyst
- Location: Hyderabad
- Experience Level: 8+ years
- Employment Type: Full-time

Generated Market Report

The application generates insights including:

- Total unique job postings analysed
- Hiring outlook
- Top employers
- Available salary statistics
- In-demand skills
- Market insights
- Hiring recommendations

Reports can be downloaded in JSON and Markdown formats.

Agent Workflow

The application follows a LangGraph-based workflow:

1. Intake: Understands the user's hiring request.
2. Clarification: Asks questions when essential details are missing.
3. Search Planning: Generates relevant job titles and keywords.
4. Job Fetching: Retrieves real job postings through the Adzuna API.
5. Search Evaluation: Checks the number of collected postings and broadens the search when necessary.
6. Market Analysis: Analyses skills, salary information, employers, and hiring trends.
7. Report Generation: Produces structured market reports in JSON and Markdown formats.

The workflow uses state management, conditional routing, checkpointing, and human-in-the-loop interactions.

Data and Limitations

- Job market findings depend on the postings returned by the Adzuna API at the time of the search.
- Results represent a point-in-time snapshot, not continuous live monitoring.
- Salary insights depend on the availability of salary information in job postings.
- Skill demand reflects detected mentions in the collected job descriptions.
- Market conclusions should be interpreted within the scope of the collected data.

Future Improvements

- Integrate additional job data providers.
- Improve salary and compensation analysis.
- Add interactive market visualisations.
- Expand location and job category support.
- Deploy the application for public access.
- Improve market trend comparisons over time.

Project Purpose

This project was developed as part of the Joveo AI Enablement Internship Technical Assessment.

Built with Python, LangGraph, LangChain, Google Gemini, Adzuna API, and Streamlit.