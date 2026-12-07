
import json

from app.search import search_web
from app.llm import ask_llm
from app.verifier import verify_research_report


def answer_research_question(question):

    # Step 1: Search the web
    results = search_web(question)

    # Step 2: Prepare research sources
    sources = ""

    for index, result in enumerate(results, start=1):

        sources += f"""
Source {index}
Title: {result.get('title')}
URL: {result.get('url')}
Content: {result.get('content')}
"""

    # Step 3: Generate research report
    prompt = f"""
You are an AI research assistant.

Research Question: {question}

Use only the following search results.

Do not invent facts or sources.
Mention when information is insufficient.
Include relevant source URLs.

Research Sources:
{sources}
"""

    report = ask_llm(prompt)

    # Step 4: Verify the research report
    verification = verify_research_report(
        question,
        report,
        results
    )

    return report, verification


if __name__ == "__main__":

    question = "Applications of Generative AI in education"

    report, verification = answer_research_question(question)

    print("\n========== RESEARCH REPORT ==========\n")
    print(report)

    print("\n========== EVIDENCE VERIFICATION ==========\n")

    if verification is not None:

        print(json.dumps(
            verification,
            indent=4,
            ensure_ascii=False
        ))

    else:
        print("Verification could not be completed.")


