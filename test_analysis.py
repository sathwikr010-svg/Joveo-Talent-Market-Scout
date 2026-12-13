from analysis import (
    calculate_salary_statistics,
    calculate_skill_demand,
    calculate_top_employers,
    calculate_recency_summary
)

sample_jobs = [
    {
        "title": "Python Data Analyst",
        "description": "Python, SQL, Excel, Power BI",
        "company": "Google",
        "salary_min": 500000,
        "salary_max": 800000,
        "currency": "INR"
    },
    {
        "title": "Data Analyst",
        "description": "Python, SQL, Tableau, Statistics",
        "company": "Microsoft",
        "salary_min": 600000,
        "salary_max": 900000,
        "currency": "INR"
    },
    {
        "title": "Business Analyst",
        "description": "Excel, SQL, Communication skills",
        "company": "Google",
        "salary_min": 400000,
        "salary_max": 700000,
        "currency": "INR"
    }
]

print("\nSALARY STATISTICS:")
print(calculate_salary_statistics(sample_jobs))

print("\nSKILL DEMAND:")
print(calculate_skill_demand(sample_jobs))

print("\nTOP EMPLOYERS:")
print(calculate_top_employers(sample_jobs))
print("\nPOSTING RECENCY:")
print(calculate_recency_summary([
    {"created": "2026-12-12T10:00:00Z"},
    {"created": "2026-12-01T10:00:00Z"},
    {"created": None}
]))