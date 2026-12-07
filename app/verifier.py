
import json
import re

from app.llm import ask_llm


# Step 1: Validate evidence against original Tavily results
def validate_evidence(evidence_excerpt, source_results):

    if not evidence_excerpt:
        return False

    normalized_excerpt = re.sub(
        r"\s+",
        " ",
        evidence_excerpt
    ).strip().lower()

    for source in source_results:

        content = re.sub(
            r"\s+",
            " ",
            source.get("content", "")
        ).strip().lower()

        if normalized_excerpt in content:
            return True

    return False

def validate_source_url(source_url, source_results):

    if not source_url:
        return False

    original_urls = [
        source.get("url", "").strip().rstrip("/")
        for source in source_results
    ]

    return source_url.strip().rstrip("/") in original_urls

def calculate_quality_score(claims):

    total_claims = len(claims)

    if total_claims == 0:
        return {
            "total_claims": 0,
            "validated_claims": 0,
            "quality_score": 0
        }

    validated_claims = sum(
        1
        for claim in claims
        if claim.get("evidence_valid") is True
        and claim.get("source_url_valid") is True
    )

    quality_score = round(
        (validated_claims / total_claims) * 100,
        2
    )

    return {
        "total_claims": total_claims,
        "validated_claims": validated_claims,
        "quality_score": quality_score
    }




# Step 2: Verify research claims
def verify_research_report(question, report, source_results):

    # Prepare source text for the LLM
    sources = ""

    for index, source in enumerate(source_results, start=1):

        sources += f"""
Source {index}
Title: {source.get('title')}
URL: {source.get('url')}
Content: {source.get('content')}
"""

    prompt = f"""
You are a careful evidence verification assistant.

RESEARCH QUESTION:
{question}

GENERATED REPORT:
{report}

AVAILABLE SOURCES:
{sources}

TASK:

1. Break the report into individual factual claims.
2. Verify only the 10 most important claims.
3. Find relevant evidence in the provided source content.
4. Assign one status:

SUPPORTED: Source directly supports the complete claim.
PARTIALLY SUPPORTED: Source supports only some parts.
CONTRADICTED: Source provides evidence against the claim.
INSUFFICIENT EVIDENCE: Sources do not establish the claim.

5. Provide claim, status, exact evidence excerpt,
source title, source URL and short reason.

6. Copy evidence excerpts exactly from source content.
7. Never invent quotations or URLs.
8. If evidence is unavailable, use an empty excerpt.
9. Return valid JSON only, without Markdown.

Use this structure:

{{
    "claims": [
        {{
            "claim": "Individual factual claim",
            "status": "SUPPORTED",
            "evidence_excerpt": "Exact source text",
            "source_title": "Original source title",
            "source_url": "Original source URL",
            "reason": "Short explanation"
        }}
    ],
    "summary": "Short verification summary"
}}
"""

    verification = ask_llm(prompt)

    try:

        
         verification_data = json.loads(verification)

         # Step 3: Python independently validates evidence
         for claim in verification_data.get("claims", []):

            # Validate source URL
            url_valid = validate_source_url(
               claim.get("source_url", ""),
               source_results
            )

            claim["source_url_valid"] = url_valid

            # Validate evidence excerpt
            is_valid = validate_evidence(
               claim.get("evidence_excerpt", ""),
               source_results
            )

            claim["evidence_valid"] = is_valid

            # Update status if validation fails
            if not url_valid or not is_valid:
               claim["status"] = "INSUFFICIENT EVIDENCE"


         # Step 4: Calculate score AFTER validating all claims
         quality_score = calculate_quality_score(
            verification_data.get("claims", [])
         )

         verification_data["quality_report"] = quality_score

         return verification_data

               

    except json.JSONDecodeError:

        print("Error: LLM returned invalid JSON")
        print("Raw Response:", verification)

        return None
