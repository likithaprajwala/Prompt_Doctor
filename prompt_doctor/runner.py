"""
prompt_doctor/runner.py

Runs the student's prompt on the level's sample input by calling OpenRouter.
Returns the model's raw text output.
"""

import os
from pathlib import Path
import requests
from dotenv import load_dotenv

# Load .env from the directory this file is in, so it works regardless of CWD
dotenv_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# A capable, cheap model for running student prompts
# Try :free suffix if your account has no credits
RUNNER_MODEL = "openai/gpt-4o-mini"


def run_prompt(prompt_text: str, sample_input: str) -> str:
    """
    Send the student's prompt + sample input to OpenRouter and return the
    model's response text.

    The student's prompt is used as the system message, and the sample input
    is sent as the user message.
    """
    if not OPENROUTER_API_KEY:
        return "ERROR: OPENROUTER_API_KEY not set in .env"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": RUNNER_MODEL,
        "messages": [
            {"role": "system", "content": prompt_text},
            {"role": "user", "content": sample_input},
        ],
        "temperature": 0.2,  # low temp for consistent grading
    }

    try:
        resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"ERROR: runner failed — {e}"