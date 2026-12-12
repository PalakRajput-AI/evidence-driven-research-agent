import json

from groq import Groq
from app.config import GROQ_API_KEY


# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY, max_retries=5)

# Select the AI model
MODEL_NAME = "openai/gpt-oss-20b"


def ask_llm(prompt, max_tokens=3000, temperature=0.3, schema=None):
    """Ask the model. If a JSON schema is given, return a Python dict."""

    options = {}

    if schema is not None:
        options["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": "result",
                "strict": True,
                "schema": schema
            }
        }

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        max_completion_tokens=max_tokens,
        reasoning_effort="low",
        include_reasoning=False,
        **options
    )

    print("Finish Reason:", response.choices[0].finish_reason)
    print("Token Usage:", response.usage)

    answer = response.choices[0].message.content

    print("Response Empty:", not bool(answer))

    if schema is None:
        return answer or ""

    if not answer:
        raise RuntimeError("The model returned an empty response.")

    return json.loads(answer)


if __name__ == "__main__":

    prompt = "Explain Artificial Intelligence in simple words."

    answer = ask_llm(prompt)

    print("\nAI RESPONSE:\n")
    print(answer)