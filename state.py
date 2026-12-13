from typing import TypedDict, Optional, List, Dict, Any


class ScoutState(TypedDict, total=False):

    # User requirements
    role: str
    location: str
    experience: str
    employment_type: str
    additional_requirements: str

    # Clarification
    clarification_needed: bool
    clarification_questions: List[str]
    clarification_answers: Any

    # Search planning
    search_titles: List[str]
    search_keywords: List[str]
    search_location: str
    date_range: int
    search_attempts: int

    # Job collection
    postings: List[Dict[str, Any]]
    total_postings: int
    retry_count: int

    # Analysis
    market_analysis: Dict[str, Any]
    markdown_report: str

    # Execution notes
    run_notes: List[str]
    error: Optional[str]