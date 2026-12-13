import json
import uuid
import streamlit as st

from graph import scout_graph
from langgraph.types import Command


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="JOVEO | Talent Market Scout",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# PROFESSIONAL UI STYLING
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F4F7FC;
}

[data-testid="stSidebar"] {
    background: #101D36;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] hr {
    border-color: #34445F;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #14213D;
    letter-spacing: -1px;
}

.subtitle {
    font-size: 15px;
    color: #64748B;
    margin-top: 5px;
}

.section-label {
    font-size: 12px;
    font-weight: 700;
    color: #64748B;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
}

div[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #172554;
    font-weight: 800;
}

div[data-testid="stForm"] {
    background: #FFFFFF;
    padding: 24px;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
}

.stButton > button,
.stFormSubmitButton > button {
    background: #2563EB;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    padding: 11px 18px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #1D4ED8;
    color: white;
}

div[data-testid="stTabs"] button {
    font-weight: 600;
}

div[data-testid="stExpander"] {
    background: #FFFFFF;
    border-radius: 10px;
}

.footer {
    color: #94A3B8;
    font-size: 12px;
    text-align: center;
    padding: 25px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "result" not in st.session_state:
    st.session_state.result = None

if "pending_questions" not in st.session_state:
    st.session_state.pending_questions = []

if "waiting_for_answer" not in st.session_state:
    st.session_state.waiting_for_answer = False


config = {
    "configurable": {
        "thread_id": st.session_state.thread_id
    }
}


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("""
    <div style="padding:15px 0 20px 0;">
        <div style="font-size:27px;font-weight:800;letter-spacing:2px;">
            JOVEO
        </div>
        <div style="font-size:12px;color:#AAB8D0;">
            TALENT INTELLIGENCE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### 🎯 Talent Market Scout")

    st.caption("AI-powered recruitment intelligence")

    st.divider()

    st.markdown("**PLATFORM**")
    st.markdown("🏠  Market Research")
    st.markdown("📊  Market Analytics")
    st.markdown("📁  Reports")

    st.divider()

    st.markdown("**TECHNOLOGY**")
    st.caption("LangGraph")
    st.caption("Google Gemini")
    st.caption("Adzuna Jobs API")
    st.caption("Streamlit")

    st.divider()

    st.caption("JOVEO | AI ENABLEMENT PROJECT")
    st.caption("Version 1.0")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">Talent Market Scout</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Intelligent talent market research powered by AI and real job data.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")

st.markdown(
    '<div class="section-label">MARKET RESEARCH WORKSPACE</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# HIRING INPUT FORM
# --------------------------------------------------

st.subheader("Create Market Analysis")

st.write(
    "Enter your hiring requirements to generate an AI-powered talent market report."
)

with st.form("hiring_form"):

    col1, col2 = st.columns(2)

    with col1:
        role = st.text_input(
            "Job Role",
            placeholder="Example: Data Analyst"
        )

    with col2:
        location = st.text_input(
            "Hiring Location",
            placeholder="Example: Bangalore, India"
        )

    col3, col4 = st.columns(2)

    with col3:
        experience = st.selectbox(
            "Experience Level",
            [
                "Any",
                "Entry Level",
                "1-3 years",
                "3-5 years",
                "5-8 years",
                "8+ years"
            ]
        )

    with col4:
        employment_type = st.selectbox(
            "Employment Type",
            [
                "Any",
                "Full-time",
                "Part-time",
                "Contract"
            ]
        )

    additional = st.text_area(
        "Additional Requirements",
        placeholder="Mention skills, qualifications or other preferences..."
    )

    submitted = st.form_submit_button(
        "🚀 Generate Market Report",
        use_container_width=True
    )


# --------------------------------------------------
# START AGENT
# --------------------------------------------------

if submitted:

    if not role.strip() or not location.strip():
        st.warning("Please enter both job role and location.")

    else:

        st.session_state.result = None
        st.session_state.pending_questions = []
        st.session_state.waiting_for_answer = False
        st.session_state.thread_id = str(uuid.uuid4())

        config = {
            "configurable": {
                "thread_id": st.session_state.thread_id
            }
        }

        initial_state = {
            "role": role,
            "location": location,
            "experience": experience,
            "employment_type": employment_type,
            "additional_requirements": additional,
            "run_notes": []
        }

        with st.spinner("🔍 Researching the talent market..."):

            try:

                result = scout_graph.invoke(
                    initial_state,
                    config=config
                )

                if result.get("__interrupt__"):

                    interrupt_data = result["__interrupt__"][0].value

                    st.session_state.pending_questions = (
                        interrupt_data.get("questions", [])
                    )

                    st.session_state.waiting_for_answer = True

                else:
                    st.session_state.result = result

            except Exception as error:
                st.error(f"Agent error: {error}")


# --------------------------------------------------
# HUMAN CLARIFICATION
# --------------------------------------------------

if st.session_state.waiting_for_answer:

    st.divider()

    st.subheader("Additional Information Required")

    st.info(
        "Please answer the following questions so the AI agent "
        "can continue its research."
    )

    with st.form("clarification_form"):

        answers = {}

        for question in st.session_state.pending_questions:

            key = question.lower()

            if "role" in key:
                answers["role"] = st.text_input(question)

            elif (
                "city" in key
                or "location" in key
                or "region" in key
            ):
                answers["location"] = st.text_input(question)

            else:
                answers[question] = st.text_input(question)

        clarification_submitted = st.form_submit_button(
            "Submit Answers",
            use_container_width=True
        )

    if clarification_submitted:

        with st.spinner("Continuing market research..."):

            try:

                result = scout_graph.invoke(
                    Command(resume=answers),
                    config=config
                )

                st.session_state.waiting_for_answer = False
                st.session_state.pending_questions = []

                if result.get("__interrupt__"):

                    interrupt_data = result["__interrupt__"][0].value

                    st.session_state.pending_questions = (
                        interrupt_data.get("questions", [])
                    )

                    st.session_state.waiting_for_answer = True

                else:
                    st.session_state.result = result

            except Exception as error:
                st.error(f"Agent error: {error}")


# --------------------------------------------------
# MARKET REPORT DASHBOARD
# --------------------------------------------------

result = st.session_state.result

if result:

    if result.get("error"):

        st.error(result["error"])

        if result.get("run_notes"):

            with st.expander("View execution details"):

                for note in result["run_notes"]:
                    st.write(f"• {note}")

    elif result.get("markdown_report"):

        report = result["market_analysis"]

        st.divider()

        st.success("Market analysis generated successfully!")

        st.markdown(
            '<div class="section-label">MARKET OVERVIEW</div>',
            unsafe_allow_html=True
        )

        st.write("")

        # KPI CARDS

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Job Postings",
                report.get("total_postings", 0)
            )

        with col2:
            st.metric(
                "Hiring Outlook",
                report.get("hiring_outlook", "N/A")
            )

        with col3:
            st.metric(
                "Skills Identified",
                len(report.get("top_skills", []))
            )

        st.write("")

        # TABS

        overview_tab, skills_tab, salary_tab, report_tab = st.tabs(
            [
                "📊 Overview",
                "💡 Skills Analysis",
                "💰 Salary Insights",
                "📄 Full Report"
            ]
        )

        # OVERVIEW

        with overview_tab:

            st.subheader("Market Overview")

            st.write(report.get("demand_summary", "No summary available."))

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("#### Top Employers")

                for employer in report.get("top_employers", []):
                    st.write(f"🏢 {employer}")

            with col2:

                st.markdown("#### Hiring Outlook")

                st.info(
                    report.get("hiring_outlook", "Not available")
                )

                st.markdown("#### Posting Recency")

                st.write(
                    report.get("recency_summary", "Not available")
                )

        # SKILLS

        with skills_tab:

            st.subheader("In-Demand Skills")

            skills = report.get("top_skills", [])

            if skills:

                skill_data = {
                    item.get("skill", "Unknown"):
                    item.get("posting_count", 0)
                    for item in skills
                }

                st.bar_chart(skill_data)

                for item in skills:

                    st.write(
                        f"**{item.get('skill', 'Unknown')}** — "
                        f"{item.get('posting_count', 0)} postings"
                    )

            else:
                st.info("No skill information available.")

        # SALARY

        with salary_tab:

            st.subheader("Salary Analysis")

            salary = report.get("salary", {})

            currency = salary.get("currency") or "Currency not specified"

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Minimum Salary",
                    salary.get("minimum") or "N/A"
                )

            with col2:
                st.metric(
                    "Median Salary",
                    salary.get("median") or "N/A"
                )

            with col3:
                st.metric(
                    "Maximum Salary",
                    salary.get("maximum") or "N/A"
                )

            st.caption(f"Currency: {currency}")

            st.write(
                "Pay disclosure share: "
                f"{salary.get('pay_disclosure_share', 'N/A')}%"
            )

            st.caption(
                "Salary statistics are based only on postings "
                "that disclose salary information."
            )

        # FULL REPORT

        with report_tab:

            st.subheader("Complete Talent Market Report")

            st.markdown(result["markdown_report"])

        # MARKET INSIGHTS

        st.divider()

        st.subheader("AI Market Insights")

        for insight in report.get("insights", []):

            with st.container(border=True):

                st.write(insight.get("insight", ""))

                st.caption(
                    "Confidence: "
                    f"{insight.get('confidence', 'N/A')} | "
                    "Postings: "
                    f"{insight.get('posting_count', 0)}"
                )

        # RECOMMENDATIONS

        st.subheader("Hiring Recommendations")

        for recommendation in report.get("recommendations", []):
            st.write(f"✓ {recommendation}")

        # DOWNLOADS

        st.divider()

        st.markdown(
            '<div class="section-label">EXPORT YOUR REPORT</div>',
            unsafe_allow_html=True
        )

        st.write("")

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "📄 Download Market Report",
                data=result["markdown_report"],
                file_name="talent_market_report.md",
                mime="text/markdown",
                use_container_width=True
            )

        with col2:

            st.download_button(
                "📥 Download JSON Report",
                data=json.dumps(report, indent=4),
                file_name="talent_market_report.json",
                mime="application/json",
                use_container_width=True
            )

        # EXECUTION DETAILS

        with st.expander("View Agent Execution Details"):

            for note in report.get("run_notes", []):
                st.write(f"• {note}")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    JOVEO TALENT MARKET SCOUT |
    AI-POWERED TALENT INTELLIGENCE |
    BUILT WITH LANGGRAPH & GEMINI
</div>
""", unsafe_allow_html=True)