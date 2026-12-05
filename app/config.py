
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Read API keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")


def check_api_keys():
    """Check whether API keys are available."""

    if not GROQ_API_KEY:
        print("Groq API key is missing!")

    if not TAVILY_API_KEY:
        print("Tavily API key is missing!")

    if GROQ_API_KEY and TAVILY_API_KEY:
        print("API keys loaded successfully!")
