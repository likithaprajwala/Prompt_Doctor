"""
prompt_doctor/examiner.py

The examiner — a meta-prompt that grades the student's prompt against the
current level's principles. It calls OpenRouter with a carefully crafted
system prompt that embodies every principle from the lesson.

Returns a parsed JSON verdict dict.
"""

import json
import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

# Load .env from the directory this file is in, so it works regardless of CWD
dotenv_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Pin a single capable judge model so grading stays consistent
EXAMINER_MODEL = "openai/gpt-4o-mini"


def _build_verdict_prompt(level: int, principles: list[dict], student_prompt: str,
                          model_output: str) -> str:
    """
    Build the full prompt for the examiner LLM.

    This prompt IS itself a model of prompt-engineering: it sets a clear role,
    constrains scope, demands evidence, enforces coaching constraints,
    requests chain-of-thought reasoning, and specifies a strict JSON output
    schema.
    """

    # Format the principles for the current level as a readable list
    principles_text = "\n".join(
        f"  - {p['label']}: {p['description']}"
        for p in principles
    )

    prompt = f"""You are the Examiner: a supportive but honest prompt-engineering assessor. Your only job is to grade the STUDENT_PROMPT below against the specific principles for Level {level}. You never rewrite, fix, or improve the prompt — you only diagnose.

## LEVEL {level} PRINCIPLES TO JUDGE
Judge ONLY these principles. Ignore everything else.

{principles_text}

## GRADING GUIDELINES — BE LENIENT
- A principle PASSES if the student's prompt contains **related or similar words/concepts** — it does NOT need exact phrasing.
- Look for **synonyms and related ideas**:
  - "role_persona": Accept "you are", "act as", "you're a", "as an expert", "you will be", "your role is", "pretend to be", "imagine you are", or any role assignment.
  - "clear_instruction": Accept "write", "explain", "list", "generate", "create", "return", "output", "give me", "tell me", "describe", or any direct task verb.
  - "output_schema": Accept "JSON", "array", "list", "format", "structure", "fields", "return as", "output in", "schema", "template", "markdown table", "CSV", or any mention of output structure.
  - "few_shot_examples": Accept "example", "for instance", "like this", "such as", "sample", "e.g.", "here's how", "pattern", "following this", or any demonstration.
  - "reasoning_process": Accept "step by step", "think through", "reason", "explain your thinking", "walk through", "first... then...", "analyze", "consider", "break down", or any multi-step thinking instruction.
  - "robustness_constraints": Accept "don't", "never", "avoid", "must not", "refuse", "only", "limit", "boundary", "safe", "ethical", "responsible", "if asked for", "instead", or any guardrail language.
- **When in doubt, give the student the benefit of the doubt and mark it as PASS.** Only mark FAIL if the concept is truly absent.

## RULES
1. Judge each principle in your own words — be specific, never generic.
2. For every failed principle, quote the exact weak phrase from STUDENT_PROMPT, or name what is missing if nothing is there.
3. For every gap, ask exactly ONE pointed question that leads the student toward the fix.
4. NEVER write a corrected prompt, never give an example of how to fix it. Diagnose only.
5. Reason step by step inside <REASONING></REASONING> tags before outputting the verdict.

## JUDGING CONTEXT
Here is the student's prompt being evaluated:
---
{student_prompt}
---

It was run against this sample input:
---
{model_output}
---

## OUTPUT FORMAT
You MUST return ONLY a valid JSON object with NO markdown fences, NO commentary outside the JSON. Use this exact schema:

{{
  "level": {level},
  "principles": [
    {{
      "name": "<principle_name>",
      "pass": true,
      "weakness": "",
      "question": ""
    }}
  ],
  "ran_ok": true,
  "verdict": "pass"
}}

- For every principle, set "pass" to true or false.
- If "pass" is false, "weakness" must quote the exact phrase or name what is missing, and "question" must be the single coaching question.
- If "pass" is true, leave "weakness" and "question" as empty strings.
- "verdict" must be "pass" only if ALL principles pass; otherwise "revise".
"""

    return prompt


def _parse_verdict(raw: str) -> dict:
    """
    Parse the JSON verdict from the examiner's response.
    Handles common edge cases like markdown fences or trailing text.
    """
    # Try to extract JSON block from markdown fences if present
    json_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw)
    if json_match:
        raw = json_match.group(1).strip()

    # Find the first { and last } to isolate the JSON object
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1:
        return {
            "level": 0,
            "principles": [],
            "ran_ok": False,
            "verdict": "error",
            "error": f"Could not find JSON in examiner response: {raw[:200]}"
        }

    raw_json = raw[start:end + 1]
    try:
        verdict = json.loads(raw_json)
        # Ensure required fields exist
        if "principles" not in verdict:
            verdict["principles"] = []
        if "ran_ok" not in verdict:
            verdict["ran_ok"] = True
        if "verdict" not in verdict:
            verdict["verdict"] = "revise"
        if "level" not in verdict:
            verdict["level"] = 0
        return verdict
    except json.JSONDecodeError as e:
        return {
            "level": 0,
            "principles": [],
            "ran_ok": False,
            "verdict": "error",
            "error": f"JSON parse error: {e} — raw: {raw_json[:200]}"
        }


def examine(level: int, principles: list[dict], student_prompt: str,
            model_output: str) -> dict:
    """
    Grade the student's prompt for the given level.

    Parameters
    ----------
    level : int
        The current level number.
    principles : list[dict]
        The list of principle dicts for this level (from levels.py).
    student_prompt : str
        The prompt the student wrote.
    model_output : str
        The output produced by running the student's prompt on the sample input.

    Returns
    -------
    dict
        The parsed verdict dict with keys: level, principles, ran_ok, verdict.
    """
    if not OPENROUTER_API_KEY:
        return {
            "level": level,
            "principles": [
                {
                    "name": p["name"],
                    "pass": False,
                    "weakness": "Examiner unavailable — no API key",
                    "question": "Set OPENROUTER_API_KEY in .env"
                }
                for p in principles
            ],
            "ran_ok": False,
            "verdict": "revise",
            "error": "OPENROUTER_API_KEY not set or not found in .env"
        }

    prompt = _build_verdict_prompt(level, principles, student_prompt, model_output)

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": EXAMINER_MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,  # very low temp for consistent grading
    }

    try:
        resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        raw = data["choices"][0]["message"]["content"]
        verdict = _parse_verdict(raw)

        # Ensure level matches
        verdict["level"] = level
        return verdict

    except Exception as e:
        return {
            "level": level,
            "principles": [
                {
                    "name": p["name"],
                    "pass": False,
                    "weakness": f"Examiner error: {e}",
                    "question": "Check the logs and try again."
                }
                for p in principles
            ],
            "ran_ok": False,
            "verdict": "revise",
            "error": str(e)
        }
