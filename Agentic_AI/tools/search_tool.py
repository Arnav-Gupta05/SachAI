from langchain_google_community import GoogleSearchAPIWrapper
import os

search = GoogleSearchAPIWrapper(
    google_api_key=os.getenv("GOOGLE_CSE_API_KEY"),
    google_cse_id=os.getenv("GOOGLE_CSE_ID")
)

def run_search(query: str):
    results = search.results(query, num_results=8)  # Limit to 8 results
    formatted_results = []

    for r in results:
        # Depending on API version, r may be dict or string
        if isinstance(r, dict):
            formatted_results.append({
                "title": r.get("title", ""),
                "snippet": r.get("snippet", ""),
                "link": r.get("link", "")
            })
        else:
            formatted_results.append({
                "title": str(r),
                "snippet": "",
                "link": ""
            })

    return formatted_results







# def run_search(query: str):
#     results = search.results(query, num_results=3)  # Limit to 3 results
#     # Return only what the agent actually needs
#     return [
#         {"title": r["title"], "snippet": r["snippet"], "link": r["link"]}
#         for r in results
#     ]
