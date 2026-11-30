"""Module 02: Interacting with Web Services & REST APIs
Course practice implementation, serialization helpers, and Qwiklabs assessment solutions.

Covers:
1. Data serialization & deserialization with JSON (json.dumps / json.loads)
2. HTTP status code classification & validation
3. Parsing structured customer feedback .txt files into Python dictionaries
4. Posting JSON payloads to REST endpoints and validating HTTP 201 Created
5. Complete Qwiklabs Module 2 Lab pipeline (/data/feedback -> POST /feedback/)
"""

import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

try:
    import requests as _requests
except ImportError:
    _requests = None

FEEDBACK_KEYS = ("title", "name", "date", "feedback")


def example_function() -> bool:
    """Sample starting function for Module 02."""
    return True


def _get_requests_module(requests_module: Any = None) -> Any:
    """Return the provided requests module (or mock) or raise a helpful ImportError."""
    mod = requests_module or _requests
    if mod is None:
        raise ImportError(
            "The 'requests' library is required for HTTP calls. Install it with: "
            ".venv/bin/pip install requests"
        )
    return mod


# ==============================================================================
# Example 1: JSON Serialization & Deserialization (dumps / loads)
# ==============================================================================
def serialize_to_json(data: Any, indent: int = 2) -> str:
    """Serialize a Python dict or list into a formatted JSON string."""
    return json.dumps(data, indent=indent)


def deserialize_from_json(json_str: str) -> Any:
    """Deserialize a JSON string back into native Python objects (dict/list)."""
    return json.loads(json_str)


# ==============================================================================
# Example 2: URL & Query Parameter Builder + HTTP Status Classifier
# ==============================================================================
def build_url_with_params(base_url: str, params: dict[str, Any] | None = None) -> str:
    """Ensure base_url has a trailing slash if needed and append URL-encoded query parameters."""
    if not params:
        return base_url
    query_string = urlencode(params)
    separator = "&" if "?" in base_url else "?"
    return f"{base_url}{separator}{query_string}"


def classify_http_status(status_code: int) -> str:
    """Classify an HTTP status code into its standard RFC category."""
    if 100 <= status_code < 200:
        return "informational"
    if 200 <= status_code < 300:
        return "success"
    if 300 <= status_code < 400:
        return "redirection"
    if 400 <= status_code < 500:
        return "client_error"
    if 500 <= status_code < 600:
        return "server_error"
    raise ValueError(f"Invalid HTTP status code: {status_code}")


# ==============================================================================
# Example 3: Qwiklabs Module 2 - Parse Customer Feedback Text Files
# ==============================================================================
def parse_feedback_lines(lines: list[str]) -> dict[str, str]:
    """Convert raw lines from a feedback .txt file into a feedback dictionary.

    Expected line format:
        Line 1: title
        Line 2: name
        Line 3: date
        Line 4+: feedback (may span one or multiple lines)
    """
    cleaned = [line.strip() for line in lines]
    if len(cleaned) < 4:
        raise ValueError(
            f"Feedback file must contain at least 4 lines (title, name, date, feedback); got {len(cleaned)}."
        )

    return {
        "title": cleaned[0],
        "name": cleaned[1],
        "date": cleaned[2],
        "feedback": "\n".join(line for line in cleaned[3:] if line).strip(),
    }


def parse_feedback_file(file_path: str | Path) -> dict[str, str]:
    """Read a feedback .txt file from disk and parse it into a dictionary."""
    path = Path(file_path)
    with open(path, mode="r", encoding="utf-8") as f:
        return parse_feedback_lines(f.readlines())


# ==============================================================================
# Example 4: Qwiklabs Module 2 - Upload Feedback to Django Web Service
# ==============================================================================
def ensure_trailing_slash(url: str) -> str:
    """Ensure the Django endpoint URL ends with '/' to prevent HTTP 301 POST redirects."""
    return url if url.endswith("/") else f"{url}/"


def post_feedback(
    feedback_dict: dict[str, str],
    endpoint_url: str,
    requests_module: Any = None,
) -> int:
    """POST a single feedback dictionary as JSON and validate HTTP 201 Created.

    Returns:
        int: The HTTP response status code (201 on success).

    Raises:
        RuntimeError: If the server does not return HTTP 201 Created.
    """
    req_mod = _get_requests_module(requests_module)
    normalized_url = ensure_trailing_slash(endpoint_url)

    response = req_mod.post(normalized_url, json=feedback_dict)
    if response.status_code != 201:
        raise RuntimeError(
            f"Failed to upload feedback '{feedback_dict.get('title')}': "
            f"HTTP {response.status_code}"
        )
    return response.status_code


def process_and_upload_feedback(
    feedback_dir: str | Path = "/data/feedback",
    endpoint_url: str = "http://localhost/feedback/",
    requests_module: Any = None,
) -> list[dict[str, str]]:
    """Process all .txt files in feedback_dir and POST each entry to endpoint_url.

    Implements the complete Course 6 Module 2 Qwiklabs assessment workflow.
    Returns a list of all uploaded feedback dictionaries.
    """
    req_mod = _get_requests_module(requests_module)
    directory = Path(feedback_dir)
    uploaded: list[dict[str, str]] = []

    for filename in sorted(os.listdir(directory)):
        if filename.startswith(".") or not filename.endswith(".txt"):
            continue

        file_path = directory / filename
        if not file_path.is_file():
            continue

        entry = parse_feedback_file(file_path)
        post_feedback(entry, endpoint_url=endpoint_url, requests_module=req_mod)
        uploaded.append(entry)

    return uploaded


if __name__ == "__main__":
    print("--- 1. Parsing Sample Feedback Entry ---")
    sample_lines = [
        "Experienced salespeople\n",
        "Alex H.\n",
        "2026-11-30\n",
        "The sales team answered every question clearly and helped us choose the right plan.\n",
    ]
    feedback_data = parse_feedback_lines(sample_lines)
    print(f"Parsed dictionary:\n{feedback_data}")

    print("\n--- 2. Serializing Feedback to JSON ---")
    json_payload = serialize_to_json(feedback_data)
    print(json_payload)

    print("\n--- 3. Building URLs & Classifying Status Codes ---")
    search_url = build_url_with_params(
        "https://example.com/api/feedback", {"search": "sales team", "limit": 10}
    )
    print(f"Query URL: {search_url}")
    print(f"HTTP 201 -> {classify_http_status(201)}")
    print(f"HTTP 404 -> {classify_http_status(404)}")
