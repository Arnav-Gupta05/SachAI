from langchain_google_community import GoogleSearchAPIWrapper
import os

search = GoogleSearchAPIWrapper(
    google_api_key=os.getenv("GOOGLE_CSE_API_KEY"),
    google_cse_id=os.getenv("GOOGLE_CSE_ID")
)

# def run_search(query: str):
#     return search.run(query)


def run_search(query: str):
    results = search.results(query, num_results=3)  # Limit to 3 results
    # Return only what the agent actually needs
    return [
        {"title": r["title"], "snippet": r["snippet"], "link": r["link"]}
        for r in results
    ]
