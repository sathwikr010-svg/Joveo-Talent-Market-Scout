from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt
from schemas import SearchPlan
from state import ScoutState
from tools import search_jobs
from analysis import get_model, analyse_market, report_to_markdown


def intake_node(state: ScoutState):
    questions = []

    role = state.get("role", "").strip()
    location = state.get("location", "").strip()
    experience = state.get("experience", "").strip()
    employment_type = state.get("employment_type", "").strip()

    if not role:
        questions.append("Which job role are you hiring for?")

    elif role.lower() in ["engineer", "developer", "analyst"]:
        questions.append(
            "Could you specify the engineering discipline or specialization?"
        )

    if not location:
        questions.append(
            "Which city, region, or country should we research?"
        )

    if not experience:
        questions.append(
            "What experience level are you targeting?"
        )

    if not employment_type:
        questions.append(
            "What employment type do you prefer?"
        )

    if questions:
        return {
            "clarification_needed": True,
            "clarification_questions": questions[:3],
        }

    return {
        "clarification_needed": False,
        "clarification_questions": [],
    }


def clarification_node(state: ScoutState):
    questions = state.get("clarification_questions", [])

    answers = interrupt({
        "message": "Please clarify your hiring request.",
        "questions": questions,
    })

    return {
        "role": answers.get("role", state.get("role", "")),
        "location": answers.get("location", state.get("location", "")),
        "clarification_needed": False,
    }

def apply_clarification_node(state: ScoutState):
    answers = state.get("clarification_answers", {})

    if not isinstance(answers, dict):
        return {}

    updates = {}

    role = answers.get("role")
    location = answers.get("location")

    if isinstance(role, str) and role.strip():
        updates["role"] = role.strip()

    if isinstance(location, str) and location.strip():
        updates["location"] = location.strip()

    updates["clarification_needed"] = False

    return updates


def planning_node(state: ScoutState):
    role = state.get("role", "").strip()
    location = state.get("location", "").strip()

    if not role or not location:
        return {
            "error": "Role and location are required before searching.",
            "run_notes": ["Search stopped because role or location is missing."]
        }

    try:
        planner = get_model().with_structured_output(SearchPlan)

        prompt = f"""
        Create a job search plan.

        Job role: {role}
        Location: {location}
        Experience: {state.get("experience", "Not specified")}
        Employment type: {state.get("employment_type", "Not specified")}
        Additional requirements: {state.get("additional_requirements", "None")}

        Return up to 3 relevant job titles and useful search keywords.
        Keep every title relevant to the original role.
        """

        plan = planner.invoke(prompt)

        titles = list(dict.fromkeys(
            [role] + plan.search_titles
        ))[:3]

        return {
            "search_titles": titles,
            "search_keywords": plan.keywords,
            "search_location": location,
            "date_range": 30,
            "retry_count": 0,
            "search_attempts": 0,
            "postings": [],
            "total_postings": 0,
            "run_notes": state.get("run_notes", [])
            + ["AI-generated search plan created."]
        }

    except Exception as error:
        return {
            "error": f"Search planning failed: {error}",
            "run_notes": state.get("run_notes", [])
        }


def fetch_node(state: ScoutState):
    titles = state.get("search_titles", [])
    location = state.get("search_location", "")
    retry_count = state.get("retry_count", 0)

    if not titles:
        return {
            "error": "No search titles available.",
            "run_notes": state.get("run_notes", [])
        }

    role = titles[min(retry_count, len(titles) - 1)]

    try:
        model = get_model().bind_tools([search_jobs])

        response = model.invoke([
            (
                "system",
                "You are a job market research assistant. "
                "Use the search_jobs tool to search for real job postings. "
                "Use the exact role and location provided."
            ),
            (
                "human",
                f"Search for jobs with role: {role}. "
                f"Location: {location}. "
                "Use the job-search tool."
            ),
        ])

        if not response.tool_calls:
            return {
                "error": "Gemini did not call the job-search tool.",
                "run_notes": state.get("run_notes", [])
            }

        jobs = []
        pages_fetched = 0

        for page in (1, 2):
            result = search_jobs.invoke({
                "role": role,
                "location": location,
                "results_per_page": 50,
                "page": page
            })

            if "error" in result:
                return {
                    "error": result["error"],
                    "run_notes": state.get("run_notes", [])
                    + [f"Job search error: {result['error']}"]
                }

            page_jobs = result.get("jobs", [])
            jobs.extend(page_jobs)
            pages_fetched += 1

            if len(page_jobs) < 50:
                break

        unique = {}

        for job in state.get("postings", []) + jobs:
            job_id = job.get("id")

            if job_id:
                unique[str(job_id)] = job

        postings = list(unique.values())

        return {
            "postings": postings,
            "total_postings": len(postings),
            "search_attempts": state.get("search_attempts", 0) + 1,
            "run_notes": state.get("run_notes", []) + [
                f"Search attempt {retry_count + 1}: {role} in {location}",
                f"Fetched {len(jobs)} postings across {pages_fetched} page(s).",
                f"Total unique postings collected: {len(postings)}."
            ],
        }

    except Exception as error:
        return {
            "error": f"Job search failed: {error}",
            "run_notes": state.get("run_notes", [])
        } 

def search_decision(
    state: ScoutState,
) -> Literal["fetch_again", "analyse", "stop"]:

    if state.get("error"):
        return "stop"

    count = state.get("total_postings", 0)
    retries = state.get("retry_count", 0)

    if count < 10 and retries < 2:
        return "fetch_again"

    if count > 0:
        return "analyse"

    return "stop"
def prepare_retry(state: ScoutState):
    return {
        "retry_count": state.get("retry_count", 0) + 1,
        "run_notes": state.get("run_notes", []) + [
            "Broadening the job search because too few postings were found."
        ],
    }



def analysis_node(state: ScoutState):
    notes = list(state.get("run_notes", []))

    if state.get("total_postings", 0) < 10:
        notes.append(
            "Warning: Fewer than 10 unique postings were found. "
            "Market insights may have limited confidence."
        )

    if state.get("retry_count", 0) > 0:
        notes.append(
            f"Search broadened after {state['retry_count']} retries."
        )

    try:
        report = analyse_market(
            role=state["role"],
            location=state["location"],
            postings=state.get("postings", []),
            run_notes=notes,
        )

        return {
            "market_analysis": report.model_dump(),
            "markdown_report": report_to_markdown(report),
            "run_notes": report.run_notes,
            "error": None,
        }

    except Exception as error:
        return {
            "error": f"Market analysis failed: {error}",
            "run_notes": notes + [
                f"Analysis error: {error}"
            ],
        }


def build_graph():
    workflow = StateGraph(ScoutState)

    workflow.add_node("intake", intake_node)
    workflow.add_node("clarify", clarification_node)
    workflow.add_node("apply_clarification", apply_clarification_node)
    workflow.add_node("plan", planning_node)
    workflow.add_node("fetch", fetch_node)
    workflow.add_node("prepare_retry", prepare_retry)
    workflow.add_node("analyse", analysis_node)

    workflow.add_edge(START, "intake")

    workflow.add_conditional_edges(
        "intake",
        lambda state: (
            "clarify"
            if state.get("clarification_needed")
            else "plan"
        ),
        {
            "clarify": "clarify",
            "plan": "plan",
        },
    )

    workflow.add_edge("clarify", "apply_clarification")

    workflow.add_conditional_edges(
        "apply_clarification",
        lambda state: (
            "plan"
            if state.get("role") and state.get("location")
            else "intake"
        ),
        {
            "plan": "plan",
            "intake": "intake",
        },
    )

    workflow.add_conditional_edges(
    "plan",
    lambda state: "stop" if state.get("error") else "fetch",
    {
        "stop": END,
        "fetch": "fetch",
    },
)

    workflow.add_conditional_edges(
        "fetch",
        search_decision,
        {
            "fetch_again": "prepare_retry",
            "analyse": "analyse",
            "stop": END,
        },
    )

    workflow.add_edge("prepare_retry", "fetch")
    workflow.add_edge("analyse", END)

    return workflow.compile(checkpointer=MemorySaver())


scout_graph = build_graph()