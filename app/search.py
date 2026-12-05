
import requests
from app.config import TAVILY_API_KEY


def search_web(query):

    if not TAVILY_API_KEY:
        raise ValueError("Tavily API key is missing!")

    url = "https://api.tavily.com/search"

    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "search_depth": "basic",
        "max_results": 5
    }

    response = requests.post(url, json=payload, timeout=30)

    response.raise_for_status()

    data = response.json()

    return data.get("results", [])


if __name__ == "__main__":

    question = "Applications of Generative AI in education"

    results = search_web(question)

    print("\nSEARCH RESULTS\n")

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Title:", result.get("title"))
        print("URL:", result.get("url"))
        print("Content:", result.get("content"))
        print("-" * 50)
