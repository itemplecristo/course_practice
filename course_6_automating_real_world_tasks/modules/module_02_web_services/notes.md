# Module 02: Interacting with Web Services & REST APIs

**Course:** Google IT Automation with Python — Course 6: Automating Real-World Tasks with Python  
**Module:** Module 2 — Interacting with Web Services (Data Serialization, JSON/YAML & Python `requests`)

---

## 1. Web Services & Data Serialization

### How Web Applications & Services Communicate
* When a Python script talks to a web service over the network, it cannot transmit raw Python memory pointers (like an in-memory `dict` or `list`) directly across an HTTP connection.
* **Serialization:** Converting an in-memory data structure (such as a Python `dict` or `list`) into a flat stream of bytes or a formatted string that can be stored on disk or transmitted across a network.
* **Deserialization:** Parsing a serialized string or byte stream back into a native in-memory data structure in the receiving program.

### Comparing Common Serialization Formats

| Format | Structure | Human-Readable? | Best Use Case | Python Module |
| :--- | :--- | :---: | :--- | :--- |
| **JSON** *(JavaScript Object Notation)* | Key-value objects `{}` and arrays `[]` | Yes | REST APIs, web services, modern microservices | `import json` (Standard Library) |
| **YAML** *(YAML Ain't Markup Language)* | Indentation-based key-value hierarchy | Yes (Very) | Configuration files (Kubernetes, Docker Compose, Ansible, CI/CD) | `import yaml` (`PyYAML`) |
| **XML** *(eXtensible Markup Language)* | Nested `<tag>` elements and attributes | Partial (Verbose) | SOAP web services, enterprise/legacy systems, RSS feeds | `xml.etree.ElementTree` |
| **Protocol Buffers (Protobuf)** | Strongly-typed binary schema (`.proto`) | No (Binary) | High-throughput internal RPCs (gRPC) where speed & payload size matter | `google.protobuf` |

---

## 2. Working with JSON and YAML in Python

### Python `json` Module (`dump` vs. `dumps`, `load` vs. `loads`)
> **Memory Trick:** The trailing **`s`** in `dumps` and `loads` stands for **String** (`str`). Without the `s`, the function reads/writes directly to an open **file object**.

```python
import json

people = [
    {
        "name": "Sabrina Green",
        "username": "sgreen",
        "phone": {"office": "802-867-5309", "cell": "802-867-5310"},
        "department": "IT Infrastructure",
        "role": "Systems Administrator",
    }
]

# 1. Serialize to a JSON string in memory (json.dumps)
json_str = json.dumps(people, indent=2)
print(json_str)

# 2. Write JSON directly to a file (json.dump)
with open("people.json", "w", encoding="utf-8") as f:
    json.dump(people, f, indent=2)

# 3. Deserialize from a JSON string back into Python list/dict (json.loads)
parsed_from_str = json.loads(json_str)

# 4. Read and deserialize directly from a JSON file (json.load)
with open("people.json", "r", encoding="utf-8") as f:
    parsed_from_file = json.load(f)
```

### Python `yaml` Module (`PyYAML`)
```python
import yaml

with open("people.yaml", "w", encoding="utf-8") as f:
    yaml.safe_dump(people, f, sort_keys=False)

with open("people.yaml", "r", encoding="utf-8") as f:
    loaded_data = yaml.safe_load(f)
```

---

## 3. HTTP Fundamentals & the Python `requests` Library

### Anatomy of an HTTP Request & Response
* **URL Structure:** `https://example.com:443/api/v1/feedback?page=1&limit=10`
  * **Scheme / Protocol:** `https`
  * **Host & Port:** `example.com:443`
  * **Path / Endpoint:** `/api/v1/feedback`
  * **Query Parameters:** `?page=1&limit=10` (key-value pairs after `?`, separated by `&`)
* **Common HTTP Methods:**
  * `GET` — Retrieve a resource (read-only; parameters passed in URL query string).
  * `POST` — Create a new resource or submit data in the request body.
  * `PUT` / `PATCH` — Replace (`PUT`) or partially update (`PATCH`) an existing resource.
  * `DELETE` — Delete a resource.

### HTTP Status Code Categories
| Range | Category | Common Codes & Meanings |
| :---: | :--- | :--- |
| **`1xx`** | Informational | `100 Continue` |
| **`2xx`** | **Success** | `200 OK` (standard success), `201 Created` (new resource created via `POST`) |
| **`3xx`** | Redirection | `301 Moved Permanently`, `302 Found` |
| **`4xx`** | **Client Error** | `400 Bad Request` (invalid syntax/JSON), `401 Unauthorized`, `403 Forbidden`, `404 Not Found` |
| **`5xx`** | **Server Error** | `500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable` |

### Core `requests` Patterns

```python
import requests

# 1. GET request with query parameters (?search=grey+kitten&max_results=15)
params = {"search": "grey kitten", "max_results": 15}
response = requests.get("https://example.com/path/to/api", params=params)

print(response.request.url)   # 'https://example.com/path/to/api?search=grey+kitten&max_results=15'
print(response.status_code)   # e.g., 200
print(response.ok)            # True if status_code < 400

# 2. Fail fast with an exception if status code is 4xx or 5xx
response.raise_for_status()   # Raises requests.HTTPError on error status codes

# 3. Inspect response payload
raw_text = response.text      # Decoded Unicode string
raw_bytes = response.content  # Raw bytes (useful for images/files)
data = response.json()        # Deserializes JSON response body directly into a Python dict/list

# 4. POST request with a JSON payload
payload = {"title": "Experienced salespeople", "name": "Alex", "date": "2020-02-02", "feedback": "Great service!"}
post_resp = requests.post("http://35.192.0.1/feedback/", json=payload)
print(post_resp.request.headers["Content-Type"])  # 'application/json'
print(post_resp.request.body)                     # b'{"title": ...}'
```

> **`json=` vs. `data=` in `requests.post()`:**
> * **`requests.post(url, json=my_dict)`**: Automatically serializes `my_dict` to a JSON string and sets the HTTP header `Content-Type: application/json`. **(Preferred for REST APIs!)**
> * **`requests.post(url, data=my_dict)`**: Formats `my_dict` as URL-encoded form data (`application/x-www-form-urlencoded`).

---

## 4. Module 2 Qwiklabs Assessment Guide: *Process Text Files with Python Dictionaries and Upload to Running Web Service*

### Scenario & Requirements
You are working at a company that receives customer reviews stored as `.txt` files inside `/data/feedback/`. A Django web application (`corpweb`) is running on an external IP (`http://<corpweb-external-IP>/feedback/`).

Each `.txt` file in `/data/feedback/` has **4 fields in exact line order**:
1. **Line 1:** `title`
2. **Line 2:** `name`
3. **Line 3:** `date`
4. **Line 4+:** `feedback`

**Your script (`run.py`) must:**
1. List all `.txt` files in `/data/feedback`.
2. Parse each file into a Python dictionary with keys: `{"title": ..., "name": ..., "date": ..., "feedback": ...}`.
3. Use `requests.post()` to send each dictionary to `http://<corpweb-external-IP>/feedback/`.
4. Verify that the server responds with HTTP **`201 Created`**.

### Complete Production-Ready Script (`run.py`)

```python
#!/usr/bin/env python3
"""Parse customer feedback .txt files and POST them to the Django web service."""

import os
import requests

FEEDBACK_DIR = "/data/feedback"
# Replace <corpweb-external-IP> with the lab's external IP address
ENDPOINT_URL = "http://<corpweb-external-IP>/feedback/"
KEYS = ("title", "name", "date", "feedback")


def parse_feedback_file(file_path: str) -> dict[str, str]:
    """Read a feedback .txt file and return a dict with title, name, date, and feedback."""
    with open(file_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines()]

    return {
        "title": lines[0],
        "name": lines[1],
        "date": lines[2],
        "feedback": "\n".join(lines[3:]).strip(),
    }


def main() -> None:
    for filename in sorted(os.listdir(FEEDBACK_DIR)):
        if not filename.endswith(".txt"):
            continue

        file_path = os.path.join(FEEDBACK_DIR, filename)
        feedback_entry = parse_feedback_file(file_path)

        response = requests.post(ENDPOINT_URL, json=feedback_entry)
        if response.status_code != 201:
            print(
                f"Failed to upload {filename}: status {response.status_code} - {response.text}"
            )
        else:
            print(f"Successfully uploaded {filename} (HTTP {response.status_code})")


if __name__ == "__main__":
    main()
```

### Common Qwiklabs Module 2 Pitfalls
| Symptom / Error | Cause | Fix |
| :--- | :--- | :--- |
| **`status_code` is `400` or `301`** | Missing the trailing slash `/` in the URL (`http://<IP>/feedback` instead of `http://<IP>/feedback/`). Django redirects `POST` without a trailing slash, losing the POST body! | Always include the **trailing slash**: `http://<corpweb-external-IP>/feedback/` |
| **`status_code` is `400`** | Dictionary keys don't match the Django model field names (`title`, `name`, `date`, `feedback`) or trailing `\n` wasn't stripped from `date`. | Use `.strip()` on every line and verify exact lowercase keys: `title`, `name`, `date`, `feedback`. |
| **`ConnectionError`** | Literal `<corpweb-external-IP>` placeholder left in the script, or the Django service isn't running. | Replace `<corpweb-external-IP>` with the actual IP from the Qwiklabs instructions. |

---

## 5. Hands-On Coding Practice & Solutions

### Exercise 1: Fix the Broken Feedback Uploader
Identify and fix the **3 bugs** in this snippet:

```python
# BROKEN CODE
import os
import requests

keys = ["Title", "Name", "Date", "Feedback"]
for file in os.listdir("/data/feedback"):
    with open(file) as f:
        data = dict(zip(keys, f.readlines()))
    r = requests.post("http://34.70.10.5/feedback", data=data)
```

<details>
<summary><b>View Solution 1</b></summary>

1. **Relative Path Bug:** `open(file)` fails unless your current directory is `/data/feedback`. Use `os.path.join("/data/feedback", file)` and strip `\n` from each line.
2. **Case-Sensitive Keys:** Django expects lowercase keys `["title", "name", "date", "feedback"]`, not capitalized `["Title", ...]`.
3. **Missing Trailing Slash:** `"http://34.70.10.5/feedback"` is missing the required trailing slash `/` (`"http://34.70.10.5/feedback/"`).

```python
# FIXED CODE
import os
import requests

keys = ["title", "name", "date", "feedback"]
folder = "/data/feedback"

for file in os.listdir(folder):
    if not file.endswith(".txt"):
        continue
    full_path = os.path.join(folder, file)
    with open(full_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f]
        data = dict(zip(keys, lines))

    response = requests.post("http://34.70.10.5/feedback/", json=data)
    response.raise_for_status()
```
</details>

---

## 6. Quick Exam & CLI Reference

* **`json.dumps(obj)` vs. `json.dump(obj, fp)`:** `dumps` returns a JSON string; `dump` writes to a file pointer.
* **`json.loads(s)` vs. `json.load(fp)`:** `loads` parses a JSON string; `load` reads and parses from a file pointer.
* **`response.ok`:** Returns `True` if `status_code` is `< 400`, `False` otherwise.
* **`response.raise_for_status()`:** Raises `requests.exceptions.HTTPError` if the HTTP request returned an unsuccessful status code (`4xx` or `5xx`), and returns `None` on `2xx`.
* **Test an endpoint from the Linux terminal:**
  ```bash
  curl -i -X POST http://<corpweb-external-IP>/feedback/ \
    -H "Content-Type: application/json" \
    -d '{"title":"Test","name":"User","date":"2026-11-30","feedback":"Works!"}'
  ```
