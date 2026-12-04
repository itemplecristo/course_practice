"""Unit tests for Module 03: Automatic Output Generation (Email Delivery & PDF Reports)."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock

from course_6_automating_real_world_tasks.modules.module_03_automatic_emailing.practice import (
    build_email_message,
    cars_dict_to_table,
    example_function,
    format_car,
    format_summary_for_outputs,
    generate_pdf_report,
    load_car_sales_json,
    parse_price,
    process_car_sales,
    send_email_message,
)

SAMPLE_SALES = [
    {
        "id": 1,
        "car": {"car_make": "Ford", "car_model": "Mustang", "car_year": 2002},
        "price": "$15000.00",
        "total_sales": 120,
    },
    {
        "id": 2,
        "car": {"car_make": "Lamborghini", "car_model": "Murciélago", "car_year": 2002},
        "price": "$13724.05",
        "total_sales": 149,
    },
    {
        "id": 3,
        "car": {"car_make": "Toyota", "car_model": "Corolla", "car_year": 2015},
        "price": "$9500.00",
        "total_sales": 210,
    },
]


class TestModule03(unittest.TestCase):
    def test_example(self):
        self.assertTrue(example_function())

    def test_format_car_and_parse_price(self):
        self.assertEqual(
            format_car({"car_make": "Honda", "car_model": "Civic", "car_year": 2020}),
            "Honda Civic (2020)",
        )
        self.assertAlmostEqual(parse_price("$13,724.05"), 13724.05)

    def test_process_car_sales(self):
        summary = process_car_sales(SAMPLE_SALES)
        self.assertEqual(len(summary), 3)
        self.assertEqual(
            summary[0],
            "The Lamborghini Murciélago (2002) generated the most revenue: $2044883.45",
        )
        self.assertEqual(
            summary[1],
            "The Toyota Corolla (2015) had the most sales: 210",
        )
        self.assertEqual(
            summary[2],
            "The most popular year was 2002 with 269 sales.",
        )

        with self.assertRaises(ValueError):
            process_car_sales([])

    def test_cars_dict_to_table_and_json_loader(self):
        table = cars_dict_to_table(SAMPLE_SALES)
        self.assertEqual(table[0], ["ID", "Car", "Price", "Total Sales"])
        self.assertEqual(table[1], [1, "Ford Mustang (2002)", "$15000.00", 120])
        self.assertEqual(len(table), 4)

        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = Path(tmpdir) / "car_sales.json"
            json_path.write_text(json.dumps(SAMPLE_SALES), encoding="utf-8")
            self.assertEqual(load_car_sales_json(json_path), SAMPLE_SALES)

    def test_format_summary_for_outputs(self):
        lines = ["Line 1", "Line 2", "Line 3"]
        formatted = format_summary_for_outputs(lines)
        self.assertEqual(formatted["pdf_body"], "Line 1<br/>Line 2<br/>Line 3")
        self.assertEqual(formatted["email_body"], "Line 1\nLine 2\nLine 3")

    def test_build_email_message_with_pdf_attachment(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_file = Path(tmpdir) / "cars.pdf"
            pdf_file.write_bytes(b"%PDF-1.4 mock pdf content")

            msg = build_email_message(
                sender="automation@example.com",
                recipient="student@example.com",
                subject="Sales summary for last month",
                body="Summary line 1\nSummary line 2",
                attachment_path=pdf_file,
            )

            self.assertEqual(msg["From"], "automation@example.com")
            self.assertEqual(msg["To"], "student@example.com")
            self.assertEqual(msg["Subject"], "Sales summary for last month")
            attachments = list(msg.iter_attachments())
            self.assertEqual(len(attachments), 1)
            self.assertEqual(attachments[0].get_filename(), "cars.pdf")
            self.assertEqual(attachments[0].get_content_type(), "application/pdf")

    def test_send_email_message_local_and_ssl(self):
        mock_smtp = MagicMock()
        mock_server = MagicMock()
        mock_smtp.SMTP.return_value.__enter__.return_value = mock_server
        mock_smtp.SMTP_SSL.return_value.__enter__.return_value = mock_server

        msg = build_email_message(
            sender="automation@example.com",
            recipient="student@example.com",
            subject="Test",
            body="Hello",
        )

        # Local SMTP relay (no auth)
        send_email_message(msg, host="localhost", use_ssl=False, smtp_module=mock_smtp)
        mock_smtp.SMTP.assert_called_once_with("localhost")
        mock_server.send_message.assert_called_once_with(msg)
        mock_server.login.assert_not_called()

        # Encrypted SMTP_SSL with login
        send_email_message(
            msg,
            host="smtp.example.com",
            use_ssl=True,
            username="automation@example.com",
            password="app-password",
            smtp_module=mock_smtp,
        )
        mock_smtp.SMTP_SSL.assert_called_once_with("smtp.example.com")
        mock_server.login.assert_called_once_with(
            "automation@example.com", "app-password"
        )

    def test_generate_pdf_report_with_mocked_reportlab(self):
        mock_platypus = MagicMock()
        mock_doc = MagicMock()
        mock_platypus.SimpleDocTemplate.return_value = mock_doc

        mock_styles = MagicMock()
        mock_styles.getSampleStyleSheet.return_value = {
            "h1": "H1Style",
            "BodyText": "BodyStyle",
        }
        mock_colors = MagicMock()
        mock_colors.black = "BLACK"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_pdf = Path(tmpdir) / "reports" / "cars.pdf"
            result = generate_pdf_report(
                output_path=out_pdf,
                title="Sales summary for last month",
                additional_info="Summary<br/>Details",
                table_data=cars_dict_to_table(SAMPLE_SALES),
                platypus_module=mock_platypus,
                styles_module=mock_styles,
                colors_module=mock_colors,
            )

            self.assertEqual(result, out_pdf)
            mock_platypus.SimpleDocTemplate.assert_called_once_with(str(out_pdf))
            mock_doc.build.assert_called_once()
            flowables = mock_doc.build.call_args[0][0]
            self.assertEqual(len(flowables), 5)


if __name__ == "__main__":
    unittest.main()
