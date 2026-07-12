# 🩺 Prompt Doctor

**Prompt Doctor** is an interactive, gamified prompt-engineering trainer built with Streamlit. Write prompts, run them against real LLM inputs, and get graded by an AI examiner — level by level — until you've mastered every core technique.

---

## Screenshots

### 1. Home — Domain selector & Level overview
![Home screen](prompt%20doctor%20images/image%201.png)

### 2. Writing a prompt
![Writing a prompt](prompt%20doctor%20images/image%202.png)

### 3. Passing a level — Verdict & Sample Answer
![Pass verdict](prompt%20doctor%20images/image%203.png)

### 4. Level unlocked — Progress tracking
![Level unlocked](prompt%20doctor%20images/image%204.png)

### 5. All levels complete — Celebration screen
![All levels complete](prompt%20doctor%20images/image%205.png)

### 6. Final results — Principle-by-Principle breakdown
![Final breakdown](prompt%20doctor%20images/image%206.png)

---

## What It Does

Prompt Doctor teaches prompt engineering through a **5-level progressive ladder**. Each level introduces one new technique, building cumulatively on the previous ones. You write a system prompt, the app runs it against a fixed sample input using a real LLM (via OpenRouter), and an AI examiner grades your prompt against the level's principles. Pass all 5 levels to complete the domain.

---

## The 5-Level Ladder

| Level | Title | New Principle Introduced |
|-------|-------|--------------------------|
| L1 | Role & Instruction | Assign a persona; state the task clearly |
| L2 | Structured Output | Specify an exact output format or schema (e.g. JSON) |
| L3 | Few-Shot | Include ≥1 input-output example to guide the model |
| L4 | Chain-of-Thought | Instruct the model to reason step by step |
| L5 | Defensive Constraints | Add guardrails, safety rules, and tone boundaries |

Each level is **cumulative** — L5 checks all 6 principles from L1 through L5.

---

## Domains

Choose a domain to get context-specific sample inputs and sample answers:

- **General** — Everyday reasoning, math, and knowledge tasks
- **Python** — Code writing, review, and explanation
- **JavaScript** — Frontend patterns, async, and refactoring
- **Data Science** — ML concepts, model building, and ethics
- **Cybersecurity** — Threat analysis, incident response, and ethical hacking

Progress is tracked independently per domain, so completing General does not affect your Python progress.

---

## How It Works

```
Student writes a prompt (system message)
        ↓
runner.py sends it to OpenRouter (gpt-4o-mini)
with the level's sample input as the user message
        ↓
examiner.py sends the student prompt + model output
to a judge LLM with a meta-grading prompt
        ↓
Verdict returned: PASS or REVISE
with per-principle coaching feedback
```

- **Runner model:** `openai/gpt-4o-mini` — executes your prompt on the sample input  
- **Examiner model:** `openai/gpt-4o-mini` (low temperature) — grades your prompt against the level's principles  
- Both models are called via [OpenRouter](https://openrouter.ai)

---

## Project Structure

```
Prompt_Doctor/
├── prompt_doctor/
│   ├── app.py          # Streamlit UI — two-panel layout, session state, level logic
│   ├── levels.py       # All domain data: levels, principles, sample inputs & answers
│   ├── runner.py       # Calls OpenRouter to run the student's prompt
│   ├── examiner.py     # AI examiner — grades the prompt, returns JSON verdict
│   └── .env            # Your API key (not committed)
└── prompt doctor images/
    └── image 1-6.png   # UI screenshots
```

---

## Setup

### Prerequisites

- Python 3.10+
- An [OpenRouter](https://openrouter.ai) API key

### Install dependencies

```bash
pip install streamlit requests python-dotenv
```

### Configure your API key

Create or edit `prompt_doctor/.env`:

```
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

### Run the app

```bash
cd prompt_doctor
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## Features

- **Level locking** — each level must be passed to unlock the next
- **Per-domain progress** — independent progress tracking across 5 domains
- **Principle-by-principle feedback** — every failed principle shows the exact weakness and a coaching question
- **Sample answers** — a reference prompt is shown after grading; click "Load Sample Answer" to auto-fill it and experiment
- **Lenient grading** — the examiner accepts synonyms and related concepts, not just exact phrasing
- **Celebration on completion** — balloons on finishing all 5 levels 🎈
- **Dark theme** — easy on the eyes for long sessions

---

## Graded Principles

| Principle | What the examiner looks for |
|-----------|----------------------------|
| **Role / Persona** | "You are", "act as", "as an expert", "your role is", etc. |
| **Clear Instruction** | A direct task verb: "write", "explain", "list", "generate", etc. |
| **Output Format / Schema** | JSON, array, fields, markdown table, "return as", etc. |
| **Few-Shot Examples** | "for example", "e.g.", "like this", "here's how", sample patterns |
| **Chain-of-Thought** | "step by step", "reason through", "first… then…", "analyze" |
| **Defensive Constraints** | "don't", "never", "avoid", "refuse", "only", guardrail language |

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENROUTER_API_KEY` | Required. Your OpenRouter API key. Get one at [openrouter.ai](https://openrouter.ai) |

---

## Tech Stack

- [Streamlit](https://streamlit.io) — UI framework
- [OpenRouter](https://openrouter.ai) — LLM API gateway
- [python-dotenv](https://github.com/theskumar/python-dotenv) — environment variable loading
- [requests](https://docs.python-requests.org) — HTTP client
