import os
import re
import statistics
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from schemas import TalentMarketReport, SalaryAnalysis
from prompts import ANALYSIS_SYSTEM_PROMPT

load_dotenv()


def get_model():
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. Add it to your .env file."
        )

    return ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        google_api_key=api_key,
        temperature=0
    )


def calculate_recency_summary(postings):
    """Summarize job posting dates using actual posting data."""

    now = datetime.now(timezone.utc)
    last_7_days = 0
    last_30_days = 0
    missing_dates = 0

    for job in postings:
        created = job.get("created")

        if not created:
            missing_dates += 1
            continue

        try:
            posted_date = datetime.fromisoformat(
                str(created).replace("Z", "+00:00")
            )

            if posted_date.tzinfo is None:
                posted_date = posted_date.replace(tzinfo=timezone.utc)

            age = now - posted_date.astimezone(timezone.utc)

            if timedelta(0) <= age <= timedelta(days=7):
                last_7_days += 1

            if timedelta(0) <= age <= timedelta(days=30):
                last_30_days += 1

        except (ValueError, TypeError):
            missing_dates += 1

    return (
        f"{last_7_days} postings were published in the last 7 days. "
        f"{last_30_days} postings were published in the last 30 days. "
        f"Dates unavailable or invalid for {missing_dates} postings."
    )
def calculate_top_employers(postings, limit=5):
    """Find the most frequent employers in job postings."""

    employer_counts = {}

    for job in postings:
        company = job.get("company")

        if company and str(company).strip():
            company = str(company).strip()
            employer_counts[company] = employer_counts.get(company, 0) + 1

    return [
        company
        for company, count in sorted(
            employer_counts.items(),
            key=lambda item: item[1],
            reverse=True
        )[:limit]
    ]
def calculate_skill_demand(postings):
    """Count normalized skills once per job posting."""

    skill_aliases = {
        "Python": ["python"],
        "SQL": ["sql"],
        "Excel": ["excel", "microsoft excel"],
        "Power BI": ["power bi"],
        "Tableau": ["tableau"],
        "Machine Learning": ["machine learning"],
        "Deep Learning": ["deep learning"],
        "Statistics": ["statistics", "statistical"],
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "AWS": ["aws", "amazon web services"],
        "Azure": ["azure", "microsoft azure"],
        "Java": ["java"],
        "JavaScript": ["javascript"],
        "React": ["react", "react.js"],
        "Communication": ["communication skills"],
        "Project Management": ["project management"],
"Git": ["git", "github"],
"Linux": ["linux"],
"Docker": ["docker"],
"Kubernetes": ["kubernetes"],
"HTML": ["html"],
"CSS": ["css"],
"Node.js": ["node.js", "nodejs"],
"MongoDB": ["mongodb"],
"PostgreSQL": ["postgresql"],
"MySQL": ["mysql"],
"Big Data": ["big data"],
"Apache Spark": ["apache spark", "pyspark"],
"ETL": ["etl"],
"Data Visualization": ["data visualization"],
"Data Analysis": ["data analysis"],
"PowerPoint": ["powerpoint"],
"Critical Thinking": ["critical thinking"],
"Problem Solving": ["problem solving"],
    }

    skill_counts = {}

    for job in postings:
        description = (
            str(job.get("title") or "") + " " +
            str(job.get("description") or "")
        ).lower()

        for skill, aliases in skill_aliases.items():
            if any(
                re.search(r"\b" + re.escape(alias) + r"\b", description)
                for alias in aliases
            ):
                skill_counts[skill] = skill_counts.get(skill, 0) + 1

    return [
        {"skill": skill, "posting_count": count}
        for skill, count in sorted(
            skill_counts.items(),
            key=lambda item: item[1],
            reverse=True
        )
    ]
def calculate_salary_statistics(postings):
    """Calculate salary statistics without mixing different currencies."""

    valid_salaries = []
    disclosed_count = 0
    currencies = {}

    for job in postings:
        minimum = job.get("salary_min")
        maximum = job.get("salary_max")
        currency = job.get("currency")

        try:
            minimum = float(minimum) if minimum is not None else None
            maximum = float(maximum) if maximum is not None else None
        except (TypeError, ValueError):
            continue

        if (
            (minimum is not None and minimum < 0)
            or (maximum is not None and maximum < 0)
            or (minimum is not None and maximum is not None and minimum > maximum)
        ):
            continue

        if minimum is None and maximum is None:
            continue

        disclosed_count += 1

        if currency:
            currencies[currency] = currencies.get(currency, 0) + 1

        if minimum is not None and maximum is not None:
            valid_salaries.append((minimum + maximum) / 2)
        else:
            valid_salaries.append(
                minimum if minimum is not None else maximum
            )

    currency = max(currencies, key=currencies.get) if currencies else None

    # Do not combine salary values from different currencies.
    if len(currencies) > 1:
        valid_salaries = [
            (job.get("salary_min"), job.get("salary_max"))
            for job in []
        ]
        return {
            "minimum": None,
            "median": None,
            "maximum": None,
            "middle_50_percent": None,
            "pay_disclosure_share": round(
                disclosed_count / len(postings) * 100, 2
            ) if postings else 0,
            "currency": None,
        }

    if not valid_salaries:
        return {
            "minimum": None,
            "median": None,
            "maximum": None,
            "middle_50_percent": None,
            "pay_disclosure_share": round(
                disclosed_count / len(postings) * 100, 2
            ) if postings else 0,
            "currency": currency,
        }

    valid_salaries.sort()

    if len(valid_salaries) == 1:
        middle_50 = [valid_salaries[0], valid_salaries[0]]
    else:
        quartiles = statistics.quantiles(
            valid_salaries, n=4, method="inclusive"
        )
        middle_50 = [round(quartiles[0], 2), round(quartiles[2], 2)]

    return {
        "minimum": round(min(valid_salaries), 2),
        "median": round(statistics.median(valid_salaries), 2),
        "maximum": round(max(valid_salaries), 2),
        "middle_50_percent": middle_50,
        "pay_disclosure_share": round(
            disclosed_count / len(postings) * 100, 2
        ) if postings else 0,
        "currency": currency,
    }
def calculate_demand_summary(role, location, postings):
    """Create a demand summary based on collected job postings."""

    total = len(postings)

    if total == 0:
        return (
            f"No job postings were found for {role} in {location}."
        )

    return (
        f"A total of {total} job postings were collected for "
        f"{role} in {location}. "
        f"This represents the observed sample, not the entire job market."
    )
def analyse_market(role, location, postings, run_notes=None):
    """
    Analyse job postings and return a validated market report.
    Processes postings in batches of 200 when necessary.
    """

    if not postings:
        raise ValueError("No job postings available for analysis.")

    model = get_model().with_structured_output(TalentMarketReport)

    batches = [
        postings[i:i + 200]
        for i in range(0, len(postings), 200)
    ]

    batch_reports = []

    for batch_number, batch in enumerate(batches, start=1):
        prompt = f"""
{ANALYSIS_SYSTEM_PROMPT}

Analyse this batch of job postings.

Role: {role}
Location: {location}
Batch: {batch_number} of {len(batches)}

Number of postings in this batch: {len(batch)}

Job posting data:
{batch}

Return a complete structured report.
Use only evidence in these postings.
"""

        report = model.invoke(prompt)
        batch_reports.append(report)

    if len(batch_reports) == 1:
        final_report = batch_reports[0]
    else:
        synthesis_prompt = f"""
{ANALYSIS_SYSTEM_PROMPT}

Combine the following batch reports into one overall report.

Role: {role}
Location: {location}
Total original postings: {len(postings)}

Batch reports:
{[report.model_dump() for report in batch_reports]}

Important:
- Combine evidence across batches.
- Do not add batch totals as unique postings if duplicates exist.
- Do not invent missing salary data.
- Explain limitations in run notes.
- Return one complete structured report.
"""

        final_report = model.invoke(synthesis_prompt)

    final_report.total_postings = len(postings)
    salary_data = calculate_salary_statistics(postings)

    final_report.salary = SalaryAnalysis(**salary_data)
    final_report.top_skills = calculate_skill_demand(postings)
    final_report.top_employers = calculate_top_employers(postings)
    final_report.recency_summary = calculate_recency_summary(postings)
    final_report.demand_summary = calculate_demand_summary(
    role, location, postings
)

    if run_notes:
        final_report.run_notes.extend(run_notes)

    return final_report


def report_to_markdown(report):
    """Convert the structured report into a readable Markdown report."""

    salary = report.salary

    lines = [
        f"# Talent Market Report: {report.role}",
        f"**Location:** {report.location}",
        "",
        "## Executive Summary",
        report.demand_summary,
        "",
        "## Posting Recency",
        report.recency_summary,
        "",
        "## Market Overview",
        f"- Total postings analysed: {report.total_postings}",
        f"- Hiring outlook: {report.hiring_outlook}",
        "",
        "## Top Employers"
    ]

    lines.extend(
        [f"- {company}" for company in report.top_employers]
        or ["- No employer data available."]
    )

    lines.extend([
        "",
        "## Salary Analysis",
        f"- Minimum: {salary.minimum}",
        f"- Median: {salary.median}",
        f"- Maximum: {salary.maximum}",
        f"- Middle 50%: {salary.middle_50_percent}",
        f"- Pay disclosure share: {salary.pay_disclosure_share}",
        f"- Currency: {salary.currency}",
        "",
        "## Skills in Demand"
    ])

    lines.extend(
        [
            f"- {skill["skill"]}: {skill["posting_count"]} postings"
            for skill in report.top_skills
        ] or ["- No skill data available."]
    )

    lines.extend(["", "## Market Insights"])

    for insight in report.insights:
        lines.append(
            f"- {insight.insight} "
            f"(Confidence: {insight.confidence}; "
            f"Postings: {insight.posting_count})"
        )

    lines.extend(["", "## Recommendations"])

    lines.extend(
        [f"- {item}" for item in report.recommendations]
        or ["- No recommendations available."]
    )

    lines.extend(["", "## Run Notes"])

    lines.extend(
        [f"- {note}" for note in report.run_notes]
        or ["- No additional notes."]
    )

    return "\n".join(lines)