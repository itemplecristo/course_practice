"""Unit tests for Module 04: AI in IT Automation."""

import unittest
from unittest.mock import MagicMock

from course_6_automating_real_world_tasks.modules.module_04_ai_in_it_automation.practice import (
    audit_generated_code,
    build_script_prompt,
    example_function,
    request_ai_completion,
    sanitize_for_ai_prompt,
    triage_log_lines,
)


class TestModule04(unittest.TestCase):
    def test_example(self):
        self.assertTrue(example_function())

    def test_build_script_prompt(self):
        prompt = build_script_prompt(
            task="Rotate application logs older than 14 days",
            constraints=["Use pathlib only", "Support --dry-run"],
            sample_input="/var/log/app/*.log",
            expected_output="List of archived log paths",
        )
        self.assertIn("senior Linux systems administrator", prompt)
        self.assertIn("Rotate application logs older than 14 days", prompt)
        self.assertIn("- Use pathlib only", prompt)
        self.assertIn("- Support --dry-run", prompt)
        self.assertIn("Sample Input:\n/var/log/app/*.log", prompt)
        self.assertIn("Expected Output:\nList of archived log paths", prompt)

        with self.assertRaises(ValueError):
            build_script_prompt("   ")

    def test_sanitize_for_ai_prompt(self):
        raw = (
            "User admin@company.org from 10.24.8.15 failed auth "
            "with api_key=sk-123456 and Authorization: Bearer eyJhbGciOiJIUzI1NiJ9"
        )
        cleaned = sanitize_for_ai_prompt(raw)
        self.assertNotIn("admin@company.org", cleaned)
        self.assertNotIn("10.24.8.15", cleaned)
        self.assertNotIn("sk-123456", cleaned)
        self.assertNotIn("eyJhbGciOiJIUzI1NiJ9", cleaned)
        self.assertIn("<REDACTED_EMAIL>", cleaned)
        self.assertIn("<REDACTED_IP>", cleaned)
        self.assertIn("api_key=<REDACTED_SECRET>", cleaned)
        self.assertIn("Bearer <REDACTED_TOKEN>", cleaned)

    def test_audit_generated_code_detects_risks(self):
        unsafe_code = (
            "import os\n"
            "import subprocess\n"
            'API_KEY = "sk-live-secret999"\n'
            "def bad(arg):\n"
            "    try:\n"
            "        os.system(arg)\n"
            "        subprocess.run(arg, shell=True)\n"
            "        return eval(arg)\n"
            "    except:\n"
            "        return None\n"
        )
        findings = audit_generated_code(unsafe_code)
        joined = "\n".join(findings)
        self.assertIn("hardcoded secret", joined)
        self.assertIn("os.system()", joined)
        self.assertIn("shell=True", joined)
        self.assertIn("eval()", joined)
        self.assertIn("bare 'except:'", joined)

    def test_audit_generated_code_clean_and_syntax_error(self):
        clean_code = (
            "import os\n"
            "import subprocess\n"
            'API_KEY = os.environ.get("API_KEY")\n'
            "def check_disk():\n"
            '    return subprocess.run(["df", "-h"], check=True)\n'
        )
        self.assertEqual(audit_generated_code(clean_code), [])

        syntax_findings = audit_generated_code("def broken(:\n    pass")
        self.assertEqual(len(syntax_findings), 1)
        self.assertIn("SyntaxError", syntax_findings[0])

    def test_request_ai_completion(self):
        mock_requests = MagicMock()
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "text": "Restart db-proxy after checking pool."
        }
        mock_requests.post.return_value = mock_response

        result = request_ai_completion(
            prompt="Analyze timeout from 192.168.1.50 for bob@corp.com",
            endpoint_url="https://api.example-ai.com/v1/generate",
            api_key="test-key-from-env",
            requests_module=mock_requests,
        )

        self.assertEqual(result, "Restart db-proxy after checking pool.")
        mock_response.raise_for_status.assert_called_once()

        # Verify sensitive data was redacted before sending over the network
        _, kwargs = mock_requests.post.call_args
        sent_prompt = kwargs["json"]["prompt"]
        self.assertNotIn("192.168.1.50", sent_prompt)
        self.assertNotIn("bob@corp.com", sent_prompt)
        self.assertIn("<REDACTED_IP>", sent_prompt)
        self.assertIn("<REDACTED_EMAIL>", sent_prompt)

        with self.assertRaises(ValueError):
            request_ai_completion(
                prompt="hello",
                endpoint_url="https://api.example-ai.com/v1/generate",
                api_key="",
                requests_module=mock_requests,
            )

    def test_triage_log_lines(self):
        logs = [
            "INFO [web] Started server on 10.0.0.1",
            "ERROR [auth] Invalid password=hunter2 for user@domain.com",
            "CRITICAL [db] Primary node 10.0.2.9 unreachable",
            "ERROR [db] Replica lag exceeded 30s",
        ]
        report = triage_log_lines(logs)
        self.assertEqual(report["total_incidents"], 3)
        self.assertEqual(report["errors_by_service"], {"auth": 1, "db": 2})
        self.assertNotIn("hunter2", report["ai_triage_prompt"])
        self.assertNotIn("user@domain.com", report["ai_triage_prompt"])
        self.assertNotIn("10.0.2.9", report["ai_triage_prompt"])
        self.assertIn("<REDACTED_SECRET>", report["ai_triage_prompt"])


if __name__ == "__main__":
    unittest.main()
