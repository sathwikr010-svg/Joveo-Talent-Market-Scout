from typing import List, Optional, Literal
from pydantic import BaseModel, Field, model_validator


class MarketInsight(BaseModel):
    insight: str
    confidence: Literal["High", "Medium", "Low"]
    posting_count: int = Field(ge=0)


class SalaryAnalysis(BaseModel):
    minimum: Optional[float] = Field(default=None, ge=0)
    median: Optional[float] = Field(default=None, ge=0)
    maximum: Optional[float] = Field(default=None, ge=0)
    middle_50_percent: Optional[List[float]] = None
    pay_disclosure_share: Optional[float] = Field(
        default=None, ge=0, le=100
    )
    currency: Optional[str] = None


class SkillDemand(BaseModel):
    skill: str
    posting_count: int = Field(ge=0)


class TalentMarketReport(BaseModel):
    role: str
    location: str

    total_postings: int = Field(ge=0)
    top_employers: List[str] = Field(default_factory=list)

    demand_summary: str
    recency_summary: str

    salary: SalaryAnalysis
    top_skills: List[SkillDemand] = Field(default_factory=list)

    insights: List[MarketInsight] = Field(default_factory=list)

    recommendations: List[str] = Field(default_factory=list)

    hiring_outlook: Literal[
        "Favourable",
        "Competitive",
        "Hard to fill"
    ]

    run_notes: List[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_salary_range(self):
        if (
            self.salary.minimum is not None
            and self.salary.maximum is not None
            and self.salary.minimum > self.salary.maximum
        ):
            raise ValueError("Minimum salary cannot exceed maximum salary.")

        return self
class SearchPlan(BaseModel):
        
        search_titles: List[str] = Field(min_length=1, max_length=3)
        keywords: List[str] = Field(default_factory=list, max_length=10)
