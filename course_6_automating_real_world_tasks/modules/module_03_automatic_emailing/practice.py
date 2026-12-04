"""Module 03: Automatic Output Generation (Email Delivery & PDF Reports)
Course practice implementation, email/PDF builders, and Qwiklabs assessment solutions.

Covers:
1. Constructing EmailMessage objects with MIME-typed binary attachments
2. Sending emails cleanly via smtplib (local relay or SSL authenticated server)
3. Formatting car records and analyzing car_sales.json (revenue, top sales, top year)
4. Converting structured sales JSON into ReportLab table data (list of lists)
5. Generating PDF reports with ReportLab PLATYPUS (when reportlab is installed)
"""

from collections import defaultdict
from email.message import EmailMessage
import json
import mimetypes
import os
from pathlib import Path
import smtplib
from typing import Any


def example_function() -> bool:
    """Sample starting function for Module 03."""
    return True


# ==============================================================================
# Example 1: Building an EmailMessage with Optional MIME Attachment
# ==============================================================================
def build_email_message(
    sender: str,
    recipient: str,
    subject: str,
    body: str,
    attachment_path: str | Path | None = None,
) -> EmailMessage:
    """Create an RFC-compliant EmailMessage, optionally attaching a binary file.

    Uses mimetypes.guess_type() to determine maintype/subtype (defaulting to
    application/octet-stream when the extension is unknown).
    """
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    if attachment_path is not None:
        path = Path(attachment_path)
        mime_type, _ = mimetypes.guess_type(str(path))
        if mime_type is None:
            mime_type = "application/octet-stream"
        maintype, subtype = mime_type.split("/", 1)

        with open(path, "rb") as attachment_file:
            message.add_attachment(
                attachment_file.read(),
                maintype=maintype,
                subtype=subtype,
                filename=path.name,
            )

    return message


# ==============================================================================
# Example 2: Sending Email via SMTP (Local Relay or SSL Server)
# ==============================================================================
def send_email_message(
    message: EmailMessage,
    host: str = "localhost",
    use_ssl: bool = False,
    username: str | None = None,
    password: str | None = None,
    smtp_module: Any = None,
) -> None:
    """Send an EmailMessage through an SMTP server.

    Supports both local SMTP relays (used in Qwiklabs) and encrypted SMTP_SSL servers.
    Accepts an optional smtp_module override for offline unit testing.
    """
    mod = smtp_module or smtplib
    server_cls = mod.SMTP_SSL if use_ssl else mod.SMTP

    with server_cls(host) as mail_server:
        if username is not None and password is not None:
            mail_server.login(username, password)
        mail_server.send_message(message)


# ==============================================================================
# Example 3: Qwiklabs Module 3 - Car Sales Processing & Summary Generation
# ==============================================================================
def format_car(car: dict[str, Any]) -> str:
    """Return a nicely formatted car display string: 'Make Model (Year)'."""
    return f"{car['car_make']} {car['car_model']} ({car['car_year']})"


def parse_price(price_str: str) -> float:
    """Parse a currency string such as '$13,724.05' into a float."""
    cleaned = price_str.strip().lstrip("$").replace(",", "")
    return float(cleaned)


def process_car_sales(data: list[dict[str, Any]]) -> list[str]:
    """Analyze car sales records and return the 3 summary strings required by Qwiklabs.

    Computes:
      1. Car model that generated the most revenue (price * total_sales).
      2. Car model that had the most total sales.
      3. Most popular car year (highest combined total_sales across all models).
    """
    if not data:
        raise ValueError("Car sales data list must not be empty.")

    max_revenue_item: dict[str, Any] | None = None
    max_revenue_value = -1.0

    max_sales_item: dict[str, Any] | None = None
    max_sales_value = -1

    sales_by_year: dict[int, int] = defaultdict(int)

    for item in data:
        price = parse_price(item["price"])
        total_sales = int(item["total_sales"])
        revenue = price * total_sales

        if revenue > max_revenue_value:
            max_revenue_value = revenue
            max_revenue_item = item

        if total_sales > max_sales_value:
            max_sales_value = total_sales
            max_sales_item = item

        year = int(item["car"]["car_year"])
        sales_by_year[year] += total_sales

    popular_year, popular_year_sales = max(
        sales_by_year.items(), key=lambda pair: pair[1]
    )

    return [
        f"The {format_car(max_revenue_item['car'])} generated the most revenue: ${max_revenue_value:.2f}",
        f"The {format_car(max_sales_item['car'])} had the most sales: {max_sales_value}",
        f"The most popular year was {popular_year} with {popular_year_sales} sales.",
    ]


def cars_dict_to_table(car_data: list[dict[str, Any]]) -> list[list[Any]]:
    """Convert car_sales.json records into a 2D list suitable for ReportLab Table."""
    table_data: list[list[Any]] = [["ID", "Car", "Price", "Total Sales"]]
    for item in car_data:
        table_data.append(
            [
                item["id"],
                format_car(item["car"]),
                item["price"],
                item["total_sales"],
            ]
        )
    return table_data


def format_summary_for_outputs(summary_lines: list[str]) -> dict[str, str]:
    """Return properly formatted summary text for both PDF (<br/>) and Email (\\n)."""
    return {
        "pdf_body": "<br/>".join(summary_lines),
        "email_body": "\n".join(summary_lines),
    }


def load_car_sales_json(json_path: str | Path) -> list[dict[str, Any]]:
    """Load car sales JSON data from disk."""
    with open(json_path, mode="r", encoding="utf-8") as f:
        return json.load(f)


# ==============================================================================
# Example 4: Generating a PDF Report with ReportLab PLATYPUS
# ==============================================================================
def generate_pdf_report(
    output_path: str | Path,
    title: str,
    additional_info: str,
    table_data: list[list[Any]],
    platypus_module: Any = None,
    styles_module: Any = None,
    colors_module: Any = None,
) -> Path:
    """Build a PDF report containing a title, summary paragraph, and styled table.

    Uses ReportLab's PLATYPUS framework when installed, or accepts mock modules
    for unit testing without ReportLab installed.
    """
    if platypus_module is None or styles_module is None or colors_module is None:
        try:
            from reportlab.lib import colors as rl_colors
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import (
                Paragraph,
                SimpleDocTemplate,
                Spacer,
                Table,
            )
        except ImportError as exc:
            raise ImportError(
                "ReportLab is required to generate real PDFs. Install it with: "
                ".venv/bin/pip install reportlab"
            ) from exc
    else:
        SimpleDocTemplate = platypus_module.SimpleDocTemplate
        Paragraph = platypus_module.Paragraph
        Spacer = platypus_module.Spacer
        Table = platypus_module.Table
        getSampleStyleSheet = styles_module.getSampleStyleSheet
        rl_colors = colors_module

    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()
    report = SimpleDocTemplate(str(dest))
    report_title = Paragraph(title, styles["h1"])
    report_info = Paragraph(additional_info, styles["BodyText"])
    table_style = [
        ("GRID", (0, 0), (-1, -1), 1, rl_colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]
    report_table = Table(data=table_data, style=table_style, hAlign="LEFT")
    empty_line = Spacer(1, 20)

    report.build([report_title, empty_line, report_info, empty_line, report_table])
    return dest


if __name__ == "__main__":
    sample_car_sales = [
        {
            "id": 1,
            "car": {"car_make": "Ford", "car_model": "Mustang", "car_year": 2002},
            "price": "$15000.00",
            "total_sales": 120,
        },
        {
            "id": 2,
            "car": {
                "car_make": "Lamborghini",
                "car_model": "Murciélago",
                "car_year": 2002,
            },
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

    print("--- 1. Car Sales Summary Analysis ---")
    summary = process_car_sales(sample_car_sales)
    for line in summary:
        print(f"  * {line}")

    print("\n--- 2. PDF vs. Email Formatting ---")
    formatted = format_summary_for_outputs(summary)
    print(f"PDF paragraph: {formatted['pdf_body']}")

    print("\n--- 3. Table Rows for ReportLab ---")
    for row in cars_dict_to_table(sample_car_sales):
        print(f"  {row}")

    print("\n--- 4. Sample EmailMessage Preview ---")
    user = os.environ.get("USER", "student")
    email_msg = build_email_message(
        sender="automation@example.com",
        recipient=f"{user}@example.com",
        subject="Sales summary for last month",
        body=formatted["email_body"],
    )
    print(email_msg)
