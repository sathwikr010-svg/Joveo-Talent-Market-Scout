import os
import requests
from dotenv import load_dotenv
from langchain.tools import tool

load_dotenv()

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
ADZUNA_COUNTRY = os.getenv("ADZUNA_COUNTRY", "in")


@tool
def search_jobs(
    role: str,
    location: str,
    results_per_page: int = 50,
    page: int = 1
) -> dict:
    """
    Search real job postings using the Adzuna Jobs API.

    Args:
        role: Job title or keywords.
        location: City, region, or country.
        results_per_page: Number of results to request (maximum 50).
        page: Results page number.
    """

    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        return {
            "error": "Adzuna API credentials are missing. "
                     "Please configure ADZUNA_APP_ID and ADZUNA_APP_KEY."
        }

    results_per_page = max(1, min(results_per_page, 50))
    page = max(1, page)

    url = (
        f"https://api.adzuna.com/v1/api/jobs/"
        f"{ADZUNA_COUNTRY}/search/{page}"
    )

    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": results_per_page,
        "what": role,
        "where": location,
        "content-type": "application/json",
        "sort_by": "date"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        jobs = []

        for item in data.get("results", []):
            jobs.append({
                "id": item.get("id"),
                "title": item.get("title"),
                "company": item.get("company", {}).get("display_name"),
                "location": item.get("location", {}).get("display_name"),
                "description": item.get("description"),
                "created": item.get("created"),
                "salary_min": item.get("salary_min"),
                "salary_max": item.get("salary_max"),
                "currency": item.get("salary_currency"),
                "redirect_url": item.get("redirect_url")
            })

        return {
            "total_available": data.get("count", 0),
            "returned": len(jobs),
            "page": page,
            "jobs": jobs
        }

    except requests.exceptions.Timeout:
        return {"error": "Adzuna API request timed out."}

    except requests.exceptions.HTTPError as error:
        return {"error": f"Adzuna API HTTP error: {error}"}

    except requests.exceptions.RequestException as error:
        return {"error": f"Adzuna API request failed: {error}"}

    except ValueError:
        return {"error": "Adzuna returned an invalid JSON response."}