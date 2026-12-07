
from groq import Groq
from app.config import GROQ_API_KEY


# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# Select the AI model
MODEL_NAME = "openai/gpt-oss-20b"


def ask_llm(prompt):

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_completion_tokens=8000
    )

    print("Finish Reason:", response.choices[0].finish_reason)
    print("Token Usage:", response.usage)

    answer = response.choices[0].message.content

    print("Response Empty:", not bool(answer))

    return answer or ""

  
if __name__ == "__main__":

    prompt = "Explain Artificial Intelligence in simple words."

    answer = ask_llm(prompt)

    print("\nAI RESPONSE:\n")
    print(answer)