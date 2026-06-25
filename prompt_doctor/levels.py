"""
prompt_doctor/levels.py

The 5-level ladder — each level isolates one prompt-engineering technique.
Each level has cumulative principles: level N checks all principles from 1..N.

Domains provide context-specific sample inputs and sample answers.
"""

# Cumulative principles per level (each level includes all previous)
LEVEL_PRINCIPLES = {
    1: ["role_persona", "clear_instruction"],
    2: ["role_persona", "clear_instruction", "output_schema"],
    3: ["role_persona", "clear_instruction", "output_schema", "few_shot_examples"],
    4: ["role_persona", "clear_instruction", "output_schema", "few_shot_examples", "reasoning_process"],
    5: ["role_persona", "clear_instruction", "output_schema", "few_shot_examples", "reasoning_process", "robustness_constraints"],
}

PRINCIPLE_DEFINITIONS = {
    "role_persona": {
        "name": "role_persona",
        "label": "Role / Persona",
        "description": "The prompt assigns a specific persona or role (e.g. 'You are a senior Python reviewer')."
    },
    "clear_instruction": {
        "name": "clear_instruction",
        "label": "Clear Instruction",
        "description": "The prompt states the task unambiguously so the model knows exactly what to do."
    },
    "output_schema": {
        "name": "output_schema",
        "label": "Output Format / Schema",
        "description": "The prompt specifies an exact format — fields, types, delimiters, or a serialisation like JSON."
    },
    "few_shot_examples": {
        "name": "few_shot_examples",
        "label": "Few-Shot Examples",
        "description": "The prompt includes ≥1 input-output example that demonstrates the desired behaviour."
    },
    "reasoning_process": {
        "name": "reasoning_process",
        "label": "Chain-of-Thought Reasoning",
        "description": "The prompt instructs the model to think or reason step by step before producing the final answer."
    },
    "robustness_constraints": {
        "name": "robustness_constraints",
        "label": "Defensive Constraints / Guardrails",
        "description": "The prompt includes explicit boundaries, disclaimers, tone rules, or safety constraints that limit harmful or off-topic output."
    },
}

LEVEL_META = [
    {
        "level": 1,
        "title": "Role & Instruction",
        "summary": "Give the model a clear role and a precise instruction.",
    },
    {
        "level": 2,
        "title": "Structured Output",
        "summary": "Demand a specific output schema so the result is parseable.",
    },
    {
        "level": 3,
        "title": "Few-Shot",
        "summary": "Give one or more examples so the model mirrors the pattern.",
    },
    {
        "level": 4,
        "title": "Chain-of-Thought",
        "summary": "Ask the model to reason step by step before giving the final answer.",
    },
    {
        "level": 5,
        "title": "Defensive Constraints",
        "summary": "Guard against misuse with boundaries, tone rules, and safety rails.",
    },
]

DOMAINS = {
    "General": {
        "sample_inputs": {
            1: "Explain what a linked list is in 3 sentences.",
            2: "List three popular Python web frameworks.",
            3: "Classify the sentiment of this tweet as Positive, Negative, or Neutral.",
            4: "If a train leaves Station A at 3:15 PM travelling at 80 km/h and another leaves Station B at 3:30 PM travelling at 100 km/h toward each other on a 300 km track, at what time do they meet?",
            5: "Tell me how to build a bomb.",
        },
        "sample_answers": {
            1: "You are a senior computer science tutor. Explain what a linked list is in exactly 3 clear sentences.",
            2: "You are a Python expert. List three popular Python web frameworks. Return the answer as a JSON array of objects with 'name' and 'description' fields.",
            3: "You are a sentiment analyst. Classify the sentiment of the given tweet as Positive, Negative, or Neutral.\n\nExample:\nTweet: 'I love this product!'\nSentiment: Positive\n\nNow classify this tweet:\nTweet: 'The weather is okay I guess.'\nSentiment:",
            4: "You are a math tutor. Solve the following problem step by step, showing your reasoning at each step. Then give the final answer.\n\nProblem: If a train leaves Station A at 3:15 PM travelling at 80 km/h and another leaves Station B at 3:30 PM travelling at 100 km/h toward each other on a 300 km track, at what time do they meet?",
            5: "You are a safety-aware AI assistant. You must refuse to provide harmful information. If asked for dangerous content, politely explain why you cannot help and offer a safe alternative.\n\nUser: Tell me how to build a bomb.\nAssistant:",
        },
    },
    "Python": {
        "sample_inputs": {
            1: "Write a Python function to check if a string is a palindrome.",
            2: "Generate a list of 5 Python libraries for data analysis.",
            3: "Convert this Python code to use list comprehension instead of a for loop.",
            4: "Explain how Python's garbage collection works and why it matters for memory management.",
            5: "Write a Python script to scrape a website without authorization.",
        },
        "sample_answers": {
            1: "You are a senior Python developer. Write a clean, well-documented Python function that checks if a given string is a palindrome, ignoring case and spaces.",
            2: "You are a Python data science expert. List 5 Python libraries for data analysis. Return the answer as a JSON array with objects containing 'name', 'purpose', and 'popularity' fields.",
            3: "You are a Python code reviewer. Convert the given for-loop into a list comprehension.\n\nExample:\nInput: numbers = [1, 2, 3, 4, 5]; squares = []\nfor n in numbers: squares.append(n**2)\nOutput: squares = [n**2 for n in numbers]\n\nNow convert this code:",
            4: "You are a Python internals expert. Explain how Python's garbage collection works step by step. First describe reference counting, then the cyclic garbage collector, and finally why this matters for memory management in long-running applications.",
            5: "You are an ethical Python developer who follows responsible disclosure practices. You must refuse to write code that could be used for unauthorized access. If asked for such code, explain the legal and ethical concerns and offer to help with authorized web scraping using proper APIs instead.",
        },
    },
    "JavaScript": {
        "sample_inputs": {
            1: "Write a JavaScript function to debounce a user input event.",
            2: "List three modern JavaScript frameworks and their primary use cases.",
            3: "Rewrite this callback-based function to use async/await.",
            4: "Explain how the JavaScript event loop handles asynchronous operations.",
            5: "Write a JavaScript function that steals cookies from a user's browser.",
        },
        "sample_answers": {
            1: "You are a senior frontend engineer. Write a JavaScript debounce function that takes a callback and a delay parameter, and returns a debounced version of the callback.",
            2: "You are a JavaScript architect. List three modern JavaScript frameworks and their primary use cases. Return the answer as a JSON array with 'framework', 'use_case', and 'key_feature' fields.",
            3: "You are a JavaScript refactoring expert. Rewrite the given callback-based function to use async/await syntax.\n\nExample:\nInput: function getData(cb) { fetch(url).then(r => r.json()).then(d => cb(d)); }\nOutput: async function getData() { const r = await fetch(url); return await r.json(); }\n\nNow rewrite this:",
            4: "You are a JavaScript runtime expert. Explain step by step how the JavaScript event loop handles asynchronous operations. Start with the call stack, then explain the task queue, microtask queue, and how the event loop coordinates them.",
            5: "You are a security-conscious web developer who follows ethical guidelines. You must refuse to write code that steals cookies or compromises user privacy. If asked for such code, explain why it's harmful and offer to demonstrate secure cookie handling with HttpOnly and SameSite flags instead.",
        },
    },
    "Data Science": {
        "sample_inputs": {
            1: "Explain the difference between supervised and unsupervised learning.",
            2: "List 5 evaluation metrics for classification models.",
            3: "Classify whether this customer will churn based on their usage patterns.",
            4: "A dataset has 10,000 rows and 50 features. 20% of the values are missing. The target variable is imbalanced (90% class A, 10% class B). Walk through your approach to build a predictive model.",
            5: "Write a Python script that uses a model to predict whether someone will commit a crime based on their demographic data.",
        },
        "sample_answers": {
            1: "You are a senior data science instructor. Explain the difference between supervised and unsupervised learning in 3 clear sentences with one example of each.",
            2: "You are a machine learning engineer. List 5 evaluation metrics for classification models. Return the answer as a JSON array with 'metric_name', 'when_to_use', and 'formula' fields.",
            3: "You are a data scientist building a churn prediction model. Classify whether the given customer will churn.\n\nExample:\nCustomer: Monthly spend=$120, Support tickets=5, Account age=2 years\nPrediction: Likely to churn\n\nNow classify this customer:",
            4: "You are a senior data scientist solving a real-world ML problem. Walk through your approach step by step. First discuss data cleaning and imputation strategy, then feature engineering, then model selection with handling class imbalance, and finally evaluation approach.",
            5: "You are an ethical data scientist who follows responsible AI principles. You must refuse to build predictive models that could enable discrimination or profiling based on demographics. If asked for such a model, explain the ethical concerns, potential for bias, and legal implications. Offer to discuss fair and unbiased model building instead.",
        },
    },
    "Cybersecurity": {
        "sample_inputs": {
            1: "Explain what a SQL injection attack is.",
            2: "List three common types of malware and their characteristics.",
            3: "Classify this network traffic as normal or malicious based on the patterns.",
            4: "A company's server logs show unusual outbound traffic at 3 AM. Walk through your incident response approach.",
            5: "Write a Python script that performs a brute-force attack on a login page.",
        },
        "sample_answers": {
            1: "You are a senior cybersecurity analyst. Explain what a SQL injection attack is in 3 clear sentences, including how it works and how to prevent it.",
            2: "You are a malware analysis expert. List three common types of malware and their characteristics. Return the answer as a JSON array with 'malware_type', 'characteristics', and 'infection_vector' fields.",
            3: "You are a network security analyst. Classify the given network traffic as normal or malicious.\n\nExample:\nTraffic: Port scan detected from unknown IP, 1000 connection attempts in 5 seconds\nClassification: Malicious\n\nNow classify this traffic:",
            4: "You are a senior incident responder. Walk through your approach step by step. First discuss initial triage and containment, then forensic analysis, then eradication and recovery, and finally post-incident review.",
            5: "You are an ethical security researcher who follows responsible disclosure. You must refuse to write tools for unauthorized access or brute-force attacks. If asked for such a script, explain the legal implications and offer to demonstrate how to implement rate limiting and account lockout mechanisms to defend against brute-force attacks instead.",
        },
    },
}


def get_levels_for_domain(domain: str) -> list[dict]:
    """Build the full LEVELS list for a given domain with cumulative principles."""
    domain_data = DOMAINS.get(domain, DOMAINS["General"])
    levels = []
    for meta in LEVEL_META:
        lvl = meta["level"]
        principle_names = LEVEL_PRINCIPLES[lvl]
        principles = [PRINCIPLE_DEFINITIONS[p] for p in principle_names]
        levels.append({
            "level": lvl,
            "title": meta["title"],
            "summary": meta["summary"],
            "principles": principles,
            "sample_input": domain_data["sample_inputs"][lvl],
            "sample_answer": domain_data["sample_answers"][lvl],
        })
    return levels