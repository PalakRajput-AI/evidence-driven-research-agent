import requests

from app.config import TAVILY_API_KEY


def search_web(query):

    if not TAVILY_API_KEY:
        raise ValueError("Tavily API key is missing!")

    url = "https://api.tavily.com/search"

    headers = {"Authorization": f"Bearer {TAVILY_API_KEY}"}

    payload = {
        "query": query,
        "search_depth": "advanced",
        "max_results": 5,
        "include_raw_content": True
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    results = data.get("results", [])

    # Prefer raw content when available.
    # Keep original content as a fallback.
    for result in results:

        raw_content = result.get("raw_content")

        if raw_content and raw_content.strip():
            result["content"] = raw_content

    return results


if __name__ == "__main__":

    question = "Applications of Generative AI in education"

    results = search_web(question)

    print("\nSEARCH RESULTS\n")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Title:", result.get("title"))
        print("URL:", result.get("url"))
        print("Content:", result.get("content", "")[:1500])
