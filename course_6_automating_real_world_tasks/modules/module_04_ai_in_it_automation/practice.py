"""Module 04: AI in IT Automation
Course practice implementation: prompt engineering, PII/secret redaction,
static security auditing of AI-generated code, LLM API calls, and log triage.

Covers:
1. Structured prompt generation for IT automation scripts (C-T-C-I-E framework)
2. Sanitizing sensitive data (API keys, passwords, emails, IPv4 addresses) before prompting AI
3. Auditing AI-generated Python scripts for security & reliability anti-patterns (AST + regex)
4. Calling a generative AI REST endpoint safely with timeout and status validation
5. Hybrid deterministic + AI workflow: parsing server logs and generating an incident triage prompt
"""

import ast
from collections import Counter
import re
from typing import Any

try:
    import requests as _requests
except ImportError:
    _requests = None


def example_function() -> bool:
    """Sample starting function for Module 04."""
    return True


def _get_requests_module(requests_module: Any = None) -> Any:
    """Return the provided requests module (or mock) or raise a helpful ImportError."""
    mod = requests_module or _requests
    if mod is None:
        raise ImportError(
            "The 'requests' library is required for AI HTTP API calls. Install it with: "
            ".venv/bin/pip install requests"
        )
    return mod


# ==============================================================================
# Example 1: Structured Prompt Builder (C-T-C-I-E Framework)
# ==============================================================================
def build_script_prompt(
    task: str,
    role: str = "senior Linux systems administrator",
    language: str = "Python 3.12",
    constraints: list[str] | None = None,
    sample_input: str | None = None,
    expected_output: str | None = None,
) -> str:
    """Build a structured, unambiguous prompt for generating an IT automation script.

    Follows the C-T-C-I-E framework:
      - Context / Role
      - Task / Goal
      - Constraints
      - Input / Output examples
      - Error handling & testing expectations
    """
    if not task or not task.strip():
        raise ValueError("Task description must not be empty.")

    sections = [
        f"Role: Act as a {role} writing production-quality {language} code.",
        f"Task: {task.strip()}",
    ]

    if constraints:
        formatted_constraints = "\n".join(f"- {item}" for item in constraints)
        sections.append(f"Constraints:\n{formatted_constraints}")

    if sample_input:
        sections.append(f"Sample Input:\n{sample_input.strip()}")

    if expected_output:
        sections.append(f"Expected Output:\n{expected_output.strip()}")

    sections.append(
        "Requirements:\n"
        "- Include docstrings, type hints, and explicit error handling.\n"
        "- Avoid unsafe patterns (no eval/exec, no shell=True, no hardcoded secrets).\n"
        "- Provide unit tests covering normal and edge cases."
    )
    return "\n\n".join(sections)


# ==============================================================================
# Example 2: Secret & PII Sanitizer Before Sending Data to External AI Tools
# ==============================================================================
_SECRET_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    # Key-value secrets (e.g., api_key=..., password: ..., token="...")
    (
        re.compile(
            r"(?i)\b(api[_-]?key|password|passwd|secret|token)\s*([:=])\s*['\"]?[^\s,'\";]+['\"]?"
        ),
        r"\1\2<REDACTED_SECRET>",
    ),
    # Bearer tokens in HTTP Authorization headers
    (
        re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]+=*"),
        "Bearer <REDACTED_TOKEN>",
    ),
    # Email addresses (PII)
    (
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "<REDACTED_EMAIL>",
    ),
    # IPv4 addresses (internal/external infrastructure IPs)
    (
        re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
        "<REDACTED_IP>",
    ),
]


def sanitize_for_ai_prompt(raw_text: str) -> str:
    """Redact credentials, tokens, emails, and IPv4 addresses before sharing with an LLM."""
    sanitized = raw_text
    for pattern, replacement in _SECRET_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    return sanitized


# ==============================================================================
# Example 3: Static Safety Auditor for AI-Generated Python Code
# ==============================================================================
def audit_generated_code(source_code: str) -> list[str]:
    """Inspect AI-generated Python code and return a list of security/quality findings.

    Checks performed via Python's AST (plus secret pattern checks):
      - Syntax validity
      - Dangerous built-ins: eval(), exec()
      - Shell execution risks: os.system(), subprocess.*(..., shell=True)
      - Bare except clauses (swallowing SystemExit / KeyboardInterrupt)
      - Potential hardcoded secret assignments (API_KEY, PASSWORD, TOKEN, SECRET)
    """
    findings: list[str] = []

    try:
        tree = ast.parse(source_code)
    except SyntaxError as exc:
        return [f"SyntaxError on line {exc.lineno}: {exc.msg}"]

    for node in ast.walk(tree):
        # 1. Check function calls
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in {"eval", "exec"}:
                findings.append(
                    f"Line {node.lineno}: Avoid dangerous built-in '{func.id}()'."
                )
            elif isinstance(func, ast.Attribute):
                if (
                    isinstance(func.value, ast.Name)
                    and func.value.id == "os"
                    and func.attr == "system"
                ):
                    findings.append(
                        f"Line {node.lineno}: Avoid 'os.system()'; use 'subprocess.run([...])' without a shell."
                    )
                if (
                    isinstance(func.value, ast.Name)
                    and func.value.id == "subprocess"
                    and func.attr
                    in {"run", "Popen", "call", "check_call", "check_output"}
                ):
                    for kw in node.keywords:
                        if (
                            kw.arg == "shell"
                            and isinstance(kw.value, ast.Constant)
                            and kw.value.value is True
                        ):
                            findings.append(
                                f"Line {node.lineno}: Avoid 'subprocess.{func.attr}(..., shell=True)' to prevent command injection."
                            )

        # 2. Check bare except clauses
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(
                f"Line {node.lineno}: Avoid bare 'except:'; catch specific exception types."
            )

        # 3. Check hardcoded secret variable assignments
        elif isinstance(node, ast.Assign):
            if isinstance(node.value, ast.Constant) and isinstance(
                node.value.value, str
            ):
                val = node.value.value.strip()
                if val and not val.startswith("<"):
                    for target in node.targets:
                        if isinstance(target, ast.Name) and re.search(
                            r"(?i)(api_?key|secret|password|token)", target.id
                        ):
                            findings.append(
                                f"Line {node.lineno}: Potential hardcoded secret in '{target.id}'; load from environment variables."
                            )

    return findings


# ==============================================================================
# Example 4: Programmatic Generative AI API Call (REST + JSON)
# ==============================================================================
def request_ai_completion(
    prompt: str,
    endpoint_url: str,
    api_key: str,
    model: str = "gemini-flash",
    temperature: float = 0.2,
    timeout: int = 15,
    requests_module: Any = None,
) -> str:
    """Send a sanitized prompt to a generative AI HTTP endpoint and return the response text.

    Automatically sanitizes the prompt before sending, enforces low temperature for
    deterministic IT automation tasks, and validates HTTP status via raise_for_status().
    """
    if not api_key or not api_key.strip():
        raise ValueError(
            "An API key is required (load it from an environment variable)."
        )

    req_mod = _get_requests_module(requests_module)
    safe_prompt = sanitize_for_ai_prompt(prompt)

    headers = {
        "Authorization": f"Bearer {api_key.strip()}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "prompt": safe_prompt,
        "temperature": temperature,
    }

    response = req_mod.post(
        endpoint_url, headers=headers, json=payload, timeout=timeout
    )
    response.raise_for_status()
    body = response.json()

    if "text" not in body:
        raise KeyError("Unexpected AI API response format: missing 'text' field.")
    return str(body["text"])


# ==============================================================================
# Example 5: Hybrid Deterministic + AI Log Triage Helper
# ==============================================================================
_LOG_LINE_RE = re.compile(
    r"^(?P<level>INFO|WARNING|ERROR|CRITICAL)\s+\[(?P<service>[^\]]+)\]\s+(?P<message>.+)$"
)


def triage_log_lines(log_lines: list[str]) -> dict[str, Any]:
    """Deterministically aggregate ERROR/CRITICAL logs and build a sanitized AI triage prompt.

    Demonstrates the recommended hybrid pattern: use reliable Python code for counting
    and filtering, then pass only concise, redacted summaries to an AI model for triage.
    """
    error_counts: Counter[str] = Counter()
    sanitized_incidents: list[str] = []

    for line in log_lines:
        match = _LOG_LINE_RE.match(line.strip())
        if not match:
            continue
        level = match.group("level")
        service = match.group("service")
        message = match.group("message")

        if level in {"ERROR", "CRITICAL"}:
            error_counts[service] += 1
            sanitized_incidents.append(
                f"{level} [{service}] {sanitize_for_ai_prompt(message)}"
            )

    summary_block = (
        "\n".join(sanitized_incidents)
        if sanitized_incidents
        else "No ERROR or CRITICAL events detected."
    )
    triage_prompt = build_script_prompt(
        task="Analyze the following sanitized server error logs, identify likely root causes, and propose safe remediation steps.",
        constraints=[
            "Prioritize CRITICAL incidents before ERROR incidents.",
            "Recommend dry-run verification commands before any service restart.",
        ],
        sample_input=summary_block,
        expected_output="A concise bulleted incident triage report grouped by service.",
    )

    return {
        "total_incidents": len(sanitized_incidents),
        "errors_by_service": dict(error_counts),
        "sanitized_incidents": sanitized_incidents,
        "ai_triage_prompt": triage_prompt,
    }


if __name__ == "__main__":
    print("--- 1. Sanitizing Logs Before Prompting an AI ---")
    raw_log = (
        "ERROR [auth-api] Failed login for alice@corp.com from 192.168.10.42 "
        "using api_key=sk-prod-99887766"
    )
    print(f"Raw:       {raw_log}")
    print(f"Sanitized: {sanitize_for_ai_prompt(raw_log)}")

    print("\n--- 2. Auditing an Unsafe AI-Generated Script ---")
    unsafe_draft = (
        "import os\n"
        'API_KEY = "sk-live-secret123"\n'
        "def run(cmd):\n"
        "    try:\n"
        "        os.system(cmd)\n"
        '        return eval("1 + 1")\n'
        "    except:\n"
        "        pass\n"
    )
    for finding in audit_generated_code(unsafe_draft):
        print(f"  [!] {finding}")

    print("\n--- 3. Hybrid Log Triage Summary ---")
    sample_logs = [
        "INFO [nginx] Health check passed from 10.0.0.5",
        "ERROR [db-proxy] Connection timeout to 10.0.1.24 for user admin@example.com",
        "CRITICAL [db-proxy] Connection pool exhausted (token=abc123xyz)",
    ]
    triage = triage_log_lines(sample_logs)
    print(f"Incidents detected: {triage['total_incidents']}")
    print(f"Errors by service:  {triage['errors_by_service']}")
