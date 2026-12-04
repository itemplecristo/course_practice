# Module 04: AI in IT Automation

**Course:** Google IT Automation with Python — Course 6: Automating Real-World Tasks with Python  
**Module:** Module 4 — AI in IT Automation (Generative AI, Prompt Engineering, Script Generation & Safe Integration)

---

## 1. Generative AI in Modern IT Automation

### AI as a Force Multiplier for Sysadmins & IT Engineers
* **Generative AI & Large Language Models (LLMs):** AI systems trained on vast corpora of text and code that can generate, explain, translate, refactor, and troubleshoot scripts from natural language instructions.
* **Core IT Automation Use Cases:**
  1. **Drafting Automation Scripts:** Quickly generating starter Python, Bash, or Puppet code for log parsing, file manipulation, API integration, and system health checks.
  2. **Explaining & Documenting Legacy Code:** Summarizing unfamiliar, uncommented scripts inherited from previous teams and adding docstrings, type hints, and inline comments.
  3. **Refactoring & Modernization:** Converting brittle Bash one-liners into structured, maintainable Python modules, or upgrading deprecated library calls.
  4. **Debugging & Log Triage:** Interpreting cryptic stack traces, regex patterns, HTTP errors, and system logs to suggest root causes and fixes.
  5. **Generating Unit Tests & Edge Cases:** Drafting `unittest` / `pytest` test cases, mock fixtures, and boundary-value checks to harden production scripts.

### What AI Does Well vs. Where Human Judgment Is Essential
| AI Excels At | Human IT Engineer Must Own |
| :--- | :--- |
| Boilerplate code, regex drafting, data transformations | Architectural design & business requirements |
| Summarizing documentation, error messages, and logs | Security review, least-privilege permissions, & secrets hygiene |
| Translating between formats/languages (Bash $\leftrightarrow$ Python, JSON $\leftrightarrow$ YAML) | Validating logic against real production environments & edge cases |
| Generating initial test cases and documentation | Approving destructive or high-impact changes (Human-in-the-Loop) |

---

## 2. Prompt Engineering for IT Automation Scripts

The quality of AI-generated code depends directly on the specificity and structure of your prompt. Treat prompts like a **technical specification**.

### The 5-Part Framework for Scripting Prompts (C-T-C-I-E)
1. **Context / Role:** Define the environment and persona (e.g., *"Act as a senior Linux systems administrator writing production Python 3.12 code."*).
2. **Task / Goal:** State clearly what the script must accomplish (single responsibility).
3. **Constraints & Libraries:** Specify OS, Python version, allowed/prohibited libraries (e.g., *"Use only the Python standard library (`pathlib`, `csv`, `logging`); do not use `shell=True`."*).
4. **Input & Output Specification:** Provide exact sample input formats (file paths, log line samples, JSON schemas) and expected output formats or exit codes.
5. **Edge Cases & Error Handling:** Call out missing files, permission errors, network timeouts, empty inputs, and dry-run (`--noop` / `--dry-run`) support.

### Vague Prompt vs. Well-Engineered Prompt

| Weak Prompt (Produces Fragile Code) | Strong Prompt (Produces Production-Ready Code) |
| :--- | :--- |
| *"Write a Python script to clean up old logs."* | *"Write a Python 3.12 script using `pathlib`, `argparse`, and `logging` that scans a target directory for `.log` files older than `N` days (default: 30). Include a `--dry-run` flag that logs which files would be deleted without removing them. Handle `PermissionError` gracefully, never follow symlinks, and include type hints and docstrings."* |

### Iterative Prompting Workflow
1. **Generate** a clean first draft with explicit constraints.
2. **Audit** the generated code line-by-line for logic bugs, hallucinated methods, and security risks.
3. **Refine** with targeted follow-up prompts (e.g., *"Add retry logic with exponential backoff for HTTP 5xx errors"* or *"Write `pytest` unit tests using `tempfile.TemporaryDirectory`"*).
4. **Verify** locally in a sandbox or staging environment before deploying.

---

## 3. Security, Privacy & Responsible AI Practices

Integrating generative AI into IT workflows introduces new operational and security risks. Always enforce these safeguards:

### 1. Data Privacy & Secret Redaction (Never Leak Sensitive Data)
* **Never paste** production credentials, API keys, private SSH keys, customer PII (emails, SSNs, tokens), or proprietary internal IPs/hostnames into public LLM interfaces.
* **Sanitize first:** Replace real hostnames, IP addresses, usernames, and secrets with synthetic placeholders (e.g., `<API_KEY>`, `10.0.0.1`, `user@example.com`) before asking an AI tool to debug logs or configs.

### 2. Guarding Against AI Hallucinations & Unsafe Patterns
LLMs predict plausible tokens—they do not *execute* code or guarantee correctness. Always check for:
* **Hallucinated APIs / Packages:** Non-existent function names, wrong argument order, or fictional PyPI package names (a supply-chain risk known as *slopsquatting*).
* **Command Injection & Dangerous Calls:** Watch out for `eval()`, `exec()`, `os.system()`, or `subprocess.run(..., shell=True)` with unsanitized user or file input.
* **Hardcoded Secrets:** Replace any placeholder keys or passwords with environment variables (`os.environ.get("API_KEY")`) or a secrets manager.
* **Silent Failures:** Watch for bare `except:` clauses that swallow `KeyboardInterrupt` or hide real operational failures.

### 3. Safe Verification Workflow (Human-in-the-Loop)
1. **Static Inspection:** Read every line; run linters/formatters (`flake8`, `black`) and security scanners (`bandit`).
2. **Dry-Run / Sandbox Testing:** Run with `--dry-run` / `--noop` or against temporary directories (`tempfile.TemporaryDirectory`) and mocked endpoints.
3. **Automated Unit Tests:** Write and run `pytest` tests covering both happy paths and failure cases.
4. **Version Control & Peer Review:** Commit changes via Git and review diffs carefully before rolling out to production.

---

## 4. Programmatic AI Integration in Python Automation

Beyond using interactive chat assistants to *write* scripts, IT engineers can integrate LLM APIs directly into automation pipelines (e.g., automated incident summaries, ticket classification, or log triage) using standard HTTP `POST` requests and JSON payloads (building directly on Module 2!).

```python
import os
import requests

API_URL = "https://api.example-ai.com/v1/generate"
API_KEY = os.environ.get("AI_API_KEY")  # Never hardcode secrets!

payload = {
    "model": "gemini-flash",
    "prompt": "Summarize the top 3 root causes from these sanitized error logs:\n...",
    "temperature": 0.2,  # Low temperature for deterministic, factual IT outputs
}

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

response = requests.post(API_URL, headers=headers, json=payload, timeout=15)
response.raise_for_status()
summary = response.json()["text"]
```

> **Key Parameter — `temperature`:**
> * **Low (`0.0` – `0.3`):** More deterministic, consistent, and factual. Best for IT automation, code generation, log parsing, and structured JSON output.
> * **High (`0.7` – `1.0`):** More creative and varied. Better for brainstorming, not recommended for deterministic automation pipelines.

---

## 5. Hands-On Activity Guide: *Generate & Audit a Python Script with AI*

### Scenario
You need a script to inspect server logs, extract error counts by service, and prepare an incident brief. Suppose an AI tool gives you the following draft:

```python
# AI-GENERATED DRAFT (CONTAINS ISSUES!)
import os

API_KEY = "sk-live-1234567890abcdef"

def restart_failed_service(service_name):
    os.system(f"systemctl restart {service_name}")

def parse_logs(path):
    try:
        data = open(path).read()
        return eval(data)
    except:
        return {}
```

### Audit Checklist — What's Wrong Here?
1. **Hardcoded Secret:** `API_KEY = "sk-live-..."` leaks credentials into version control. Load from `os.environ`.
2. **Command Injection (`os.system`):** Unsanitized `service_name` passed to a shell (`os.system`) allows arbitrary command execution (e.g., `"nginx; rm -rf /"`). Use `subprocess.run(["systemctl", "restart", service_name], check=True)` with an allowlist.
3. **Arbitrary Code Execution (`eval`):** Calling `eval()` on file data is a severe vulnerability. Use `json.loads()` or structured line parsing instead.
4. **Unclosed File Handle & Bare `except:`:** Always use `with open(path, encoding="utf-8") as f:` and catch specific exceptions (e.g., `OSError`, `json.JSONDecodeError`).

---

## 6. Quick Exam & Best-Practices Checklist

* **Be specific in prompts:** Include language version, libraries, sample inputs/outputs, and error-handling expectations.
* **Sanitize before sharing:** Strip API keys, passwords, tokens, IPs, and PII before pasting logs or code into external AI tools.
* **Verify every package & API:** Confirm suggested third-party libraries actually exist on PyPI and are trusted.
* **Always test in isolation:** Run AI-generated scripts in a virtual environment, container, or sandbox with unit tests before touching production systems.
* **Keep a human in the loop:** AI accelerates authoring and troubleshooting, but the IT engineer remains accountable for reliability, security, and compliance.
