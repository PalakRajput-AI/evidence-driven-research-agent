import os
import re

import streamlit as st
from dotenv import load_dotenv

# Load environment variables from .env (used on your laptop)
load_dotenv()


def _all_secrets():
    """Return Streamlit secrets as a flat {NAME: value} dictionary."""
    found = {}

    def collect(data):
        for name, value in data.items():
            if hasattr(value, "items"):   # a [section] in the secrets box
                collect(value)
            else:
                found[name.strip().upper()] = str(value)

    try:
        collect(st.secrets)
    except Exception as error:            # no secrets file, or bad format
        print("Secrets not loaded:", type(error).__name__)

    return found


def _read_key(name, secrets):
    value = os.getenv(name) or secrets.get(name) or ""
    return value.strip().strip("\"'“”").strip()


_secrets = _all_secrets()

# Read API keys
GROQ_API_KEY = _read_key("GROQ_API_KEY", _secrets)
TAVILY_API_KEY = _read_key("TAVILY_API_KEY", _secrets)

_missing = [
    name for name, value in
    [("GROQ_API_KEY", GROQ_API_KEY), ("TAVILY_API_KEY", TAVILY_API_KEY)]
    if not value
]

# Empty when both keys are loaded, otherwise explains the problem
KEY_HELP = ""

if _missing:
    # Show only secret NAMES, never their values
    names = [n for n in _secrets if re.fullmatch(r"[A-Z_]{3,30}", n)]
    KEY_HELP = (
        f"Missing: {', '.join(_missing)}. "
        f"Secret names found: {', '.join(names) or 'none'}."
    )
