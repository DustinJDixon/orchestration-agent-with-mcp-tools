from strands import tool
from ddgs import DDGS

@tool
def websearch(keywords: str) -> str:
    try:
        results = DDGS().text(keywords, region="us-en", max_results=10)
        return results if results else "No results found"
    except Exception as e:
        return f"Exception: {e}"