"""Unit tests for Module 02: Interacting with Web Services & REST APIs."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock

from course_6_automating_real_world_tasks.modules.module_02_web_services.practice import (
    build_url_with_params,
    classify_http_status,
    deserialize_from_json,
    ensure_trailing_slash,
    example_function,
    parse_feedback_file,
    parse_feedback_lines,
    post_feedback,
    process_and_upload_feedback,
    serialize_to_json,
)


class TestModule02(unittest.TestCase):
    def test_example(self):
        self.assertTrue(example_function())

    def test_json_serialization_roundtrip(self):
        payload = {
            "title": "Great service",
            "name": "Sabrina",
            "date": "2026-11-30",
            "feedback": "Very helpful support.",
        }
        json_str = serialize_to_json(payload)
        self.assertIn('"title": "Great service"', json_str)
        self.assertEqual(deserialize_from_json(json_str), payload)

    def test_build_url_with_params(self):
        url = build_url_with_params(
            "https://example.com/api", {"search": "grey kitten", "max_results": 15}
        )
        self.assertEqual(
            url, "https://example.com/api?search=grey+kitten&max_results=15"
        )
        self.assertEqual(
            build_url_with_params("https://example.com/api"),
            "https://example.com/api",
        )

    def test_classify_http_status(self):
        self.assertEqual(classify_http_status(100), "informational")
        self.assertEqual(classify_http_status(200), "success")
        self.assertEqual(classify_http_status(201), "success")
        self.assertEqual(classify_http_status(301), "redirection")
        self.assertEqual(classify_http_status(404), "client_error")
        self.assertEqual(classify_http_status(500), "server_error")
        with self.assertRaises(ValueError):
            classify_http_status(700)

    def test_parse_feedback_lines_and_file(self):
        lines = [
            "Experienced salespeople\n",
            "Alex\n",
            "2020-02-02\n",
            "It was a great experience.\n",
            "Will buy again!\n",
        ]
        parsed = parse_feedback_lines(lines)
        self.assertEqual(
            parsed,
            {
                "title": "Experienced salespeople",
                "name": "Alex",
                "date": "2020-02-02",
                "feedback": "It was a great experience.\nWill buy again!",
            },
        )

        with self.assertRaises(ValueError):
            parse_feedback_lines(["Only one line"])

        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "001.txt"
            file_path.write_text("".join(lines), encoding="utf-8")
            self.assertEqual(parse_feedback_file(file_path), parsed)

    def test_ensure_trailing_slash(self):
        self.assertEqual(
            ensure_trailing_slash("http://35.192.0.1/feedback"),
            "http://35.192.0.1/feedback/",
        )
        self.assertEqual(
            ensure_trailing_slash("http://35.192.0.1/feedback/"),
            "http://35.192.0.1/feedback/",
        )

    def test_post_feedback_success_and_failure(self):
        mock_requests = MagicMock()
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_requests.post.return_value = mock_response

        entry = {
            "title": "Fast delivery",
            "name": "Eli",
            "date": "2026-11-30",
            "feedback": "Arrived early.",
        }
        status = post_feedback(
            entry,
            endpoint_url="http://35.192.0.1/feedback",
            requests_module=mock_requests,
        )
        self.assertEqual(status, 201)
        mock_requests.post.assert_called_once_with(
            "http://35.192.0.1/feedback/", json=entry
        )

        # Simulate HTTP 400 Bad Request failure
        mock_response.status_code = 400
        with self.assertRaises(RuntimeError):
            post_feedback(
                entry,
                endpoint_url="http://35.192.0.1/feedback/",
                requests_module=mock_requests,
            )

    def test_process_and_upload_feedback(self):
        mock_requests = MagicMock()
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_requests.post.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            fb_dir = Path(tmpdir)
            (fb_dir / ".DS_Store").write_text("ignore me", encoding="utf-8")
            (fb_dir / "001.txt").write_text(
                "Title 1\nAlice\n2026-01-01\nGreat product!\n", encoding="utf-8"
            )
            (fb_dir / "002.txt").write_text(
                "Title 2\nBob\n2026-01-02\nExcellent support!\n", encoding="utf-8"
            )

            uploaded = process_and_upload_feedback(
                feedback_dir=fb_dir,
                endpoint_url="http://35.192.0.1/feedback/",
                requests_module=mock_requests,
            )

            self.assertEqual(len(uploaded), 2)
            self.assertEqual(uploaded[0]["name"], "Alice")
            self.assertEqual(uploaded[1]["name"], "Bob")
            self.assertEqual(mock_requests.post.call_count, 2)


if __name__ == "__main__":
    unittest.main()
