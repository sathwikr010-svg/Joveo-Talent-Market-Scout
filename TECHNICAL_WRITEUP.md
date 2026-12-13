Joveo Talent Market Scout – Technical Write-up

1. Architecture

Joveo Talent Market Scout is an AI-powered talent market research agent built using Python, LangGraph, Gemini, and the Adzuna Jobs API.

The application follows a StateGraph architecture with separate nodes for:

- Intake and clarification
- Search planning
- Job fetching
- Retry and search expansion
- Market analysis
- Report generation

A typed state maintains information throughout the workflow. MemorySaver provides conversation checkpointing.

2. Human-in-the-Loop Design

The agent uses LangGraph's "interrupt()" mechanism to pause when a hiring request is incomplete.

It asks clarification questions and waits for user input. The workflow can then resume using "Command(resume=...)" with the same conversation thread.

This helps prevent the agent from making unsupported assumptions.

3. Data Collection and Analysis

The agent retrieves real job postings through the Adzuna API.

It removes duplicate postings and expands searches when fewer than 10 results are found, with a maximum of two retries.

The analysis identifies:

- In-demand skills
- Salary insights
- Hiring outlook
- Market observations
- Recruitment recommendations

Pydantic models help structure the generated market report.

4. Failure Handling

Important failure scenarios include:

- Missing hiring information: clarification is requested.
- Few job postings: search expansion is attempted.
- API timeout: an error is reported.
- Empty API results: the report should not invent market evidence.
- Invalid structured output: validation helps identify malformed data.

5. Limitations

The report represents a point-in-time snapshot of available job postings. Salary information may be missing, and skill demand depends on the collected postings.

The current Adzuna configuration is set to India.

6. Future Improvements

- Support multiple job-market countries.
- Improve API timeout handling and retry strategies.
- Add more job data providers.
- Improve long-term memory using LangGraph Store.
- Deploy the application for public access.
- Add more comprehensive automated tests.

Conclusion

Joveo Talent Market Scout demonstrates an AI-driven, human-in-the-loop recruitment research workflow that converts hiring requests into structured, evidence-based talent market reports.