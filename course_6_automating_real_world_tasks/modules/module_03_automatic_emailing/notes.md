# Module 03: Automatic Output Generation (Email Delivery & PDF Reports)

**Course:** Google IT Automation with Python — Course 6: Automating Real-World Tasks with Python  
**Module:** Module 3 — Automatic Output Generation (`email`, `smtplib`, `mimetypes` & `reportlab`)

---

## 1. Sending Emails Programmatically with Python

Python's Standard Library includes built-in modules for constructing RFC-compliant email messages (`email`), detecting file MIME types (`mimetypes`), and transmitting messages via SMTP (`smtplib`).

### Creating an Email Message (`email.message.EmailMessage`)
```python
from email.message import EmailMessage

message = EmailMessage()
sender = "automation@example.com"
recipient = "student@example.com"

message["From"] = sender
message["To"] = recipient
message["Subject"] = f"Greetings from {sender} to {recipient}!"

body = """Hey there!

I'm learning to send emails using Python!"""
message.set_content(body)
```

### Adding Attachments with `mimetypes`
* Email bodies are plain text by default; binary files (PDFs, images, spreadsheets) must be encoded with a **MIME type** (`maintype/subtype`, e.g., `application/pdf`, `image/png`) so receiving mail clients know how to display or download them.
* Use `mimetypes.guess_type(path)` to automatically determine the MIME type from the filename extension.

```python
import mimetypes
import os

attachment_path = "/tmp/cars.pdf"
attachment_filename = os.path.basename(attachment_path)

# Returns e.g. ('application/pdf', None)
mime_type, _ = mimetypes.guess_type(attachment_path)
mime_type, mime_subtype = mime_type.split("/", 1)

with open(attachment_path, "rb") as ap:
    message.add_attachment(
        ap.read(),
        maintype=mime_type,
        subtype=mime_subtype,
        filename=attachment_filename,
    )
```

### Sending Emails over SMTP (`smtplib`)
* **SMTP (Simple Mail Transfer Protocol)** is the standard protocol for transmitting email across servers.
* **Two common connection modes:**
  * **Local mail server (used in Qwiklabs):** `smtplib.SMTP("localhost")` (port `25`, no auth required inside the lab VM).
  * **Encrypted external SMTP server:** `smtplib.SMTP_SSL("smtp.example.com", 465)` with TLS/SSL encryption and authentication.
* **Never hardcode email passwords!** Use `getpass.getpass()` for interactive scripts or environment variables (`os.environ.get("SMTP_PASSWORD")`) for automated jobs.

```python
import getpass
import smtplib

# Option A: Encrypted external SMTP server with authentication
mail_server = smtplib.SMTP_SSL("smtp.example.com")
mail_server.set_debuglevel(1)  # Optional: prints raw SMTP protocol exchanges for debugging
mail_pass = getpass.getpass("Password? ")
mail_server.login(sender, mail_pass)
mail_server.send_message(message)
mail_server.quit()

# Option B: Local SMTP relay (used in Course 6 Qwiklabs)
with smtplib.SMTP("localhost") as local_server:
    local_server.send_message(message)
```

---

## 2. Generating PDF Reports with `reportlab`

**ReportLab** is a popular third-party Python library for generating PDFs programmatically. Its high-level layout engine is called **PLATYPUS** (*Page Layout and Typography Using Scripts*).

```bash
# Install ReportLab in your virtual environment
pip install reportlab
```

### Core PLATYPUS Building Blocks (`Flowables`)
| Class / Function | Module | Purpose |
| :--- | :--- | :--- |
| `SimpleDocTemplate(path)` | `reportlab.platypus` | Creates the target PDF document container. |
| `getSampleStyleSheet()` | `reportlab.lib.styles` | Provides default typography styles (`styles["h1"]`, `styles["BodyText"]`). |
| `Paragraph(text, style)` | `reportlab.platypus` | Renders styled text; supports basic inline HTML tags like `<b>`, `<i>`, `<br/>`. |
| `Spacer(width, height)` | `reportlab.platypus` | Inserts blank vertical or horizontal whitespace between flowables. |
| `Table(data, style=...)` | `reportlab.platypus` | Renders structured rows and columns from a Python `list[list[Any]]`. |
| `Drawing` & `Pie` | `reportlab.graphics.shapes` / `charts.piecharts` | Renders vector charts (pie charts, bar charts) embedded directly in the PDF. |

### Complete PDF Example (Title + Styled Table + Pie Chart)
```python
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table

fruit = {
    "elderberries": 1,
    "figs": 1,
    "apples": 2,
    "durians": 3,
    "bananas": 5,
    "cherries": 8,
    "grapes": 13,
}

# 1. Initialize document and styles
report = SimpleDocTemplate("/tmp/report.pdf")
styles = getSampleStyleSheet()
report_title = Paragraph("A Complete Inventory of My Fruit", styles["h1"])
empty_line = Spacer(1, 20)

# 2. Convert dictionary into list-of-lists for Table
table_data = [[k, v] for k, v in fruit.items()]
table_style = [
    ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
]
report_table = Table(data=table_data, style=table_style, hAlign="LEFT")

# 3. Build a Pie chart inside a Drawing flowable
report_pie = Pie(width=150, height=150)
report_pie.data = []
report_pie.labels = []
for fruit_name in sorted(fruit):
    report_pie.data.append(fruit[fruit_name])
    report_pie.labels.append(fruit_name)

report_chart = Drawing()
report_chart.add(report_pie)

# 4. Assemble and render the PDF
report.build([report_title, empty_line, report_table, empty_line, report_chart])
```

> **Line Breaks Gotcha (`<br/>` vs. `\n`):**
> * **`reportlab.platypus.Paragraph`** treats text like HTML—use **`"<br/>".join(summary)`** for line breaks inside a PDF!
> * **`EmailMessage.set_content()`** uses plain text—use **`"\n".join(summary)`** for line breaks inside an email body!

---

## 3. Module 3 Qwiklabs Assessment Guide: *Automatically Generate a PDF and Send it by Email*

### Scenario & Requirements
You are given a JSON dataset (`car_sales.json`) containing car sales records with the following schema:

```json
{
  "id": 47,
  "car": {
    "car_make": "Lamborghini",
    "car_model": "Murciélago",
    "car_year": 2002
  },
  "price": "$13724.05",
  "total_sales": 149
}
```

**Your script (`cars.py`) must:**
1. Load `car_sales.json` and calculate three summary insights:
   * **Highest Revenue Car:** Car model generating the greatest revenue (`price * total_sales`).
   * **Most Sold Car:** Car model with the highest `total_sales`.
   * **Most Popular Year:** The `car_year` with the highest combined `total_sales` across all models.
2. Generate a PDF report at **`/tmp/cars.pdf`** containing:
   * Title: `"Sales summary for last month"`
   * Summary paragraph joined with `"<br/>"`
   * Full car sales table (`ID`, `Car`, `Price`, `Total Sales`)
3. Send an email via `emails.generate()` and `emails.send()`:
   * **From:** `automation@example.com`
   * **To:** `<user>@example.com` (using `os.environ.get("USER")`)
   * **Subject:** `"Sales summary for last month"`
   * **Body:** Summary lines joined with `"\n"`
   * **Attachment:** `/tmp/cars.pdf`

### Complete Lab Logic (`process_data` & `main` in `cars.py`)
```python
#!/usr/bin/env python3
"""Process car_sales.json, generate /tmp/cars.pdf, and email the report."""

from collections import defaultdict
import json
import locale
import os
import sys

# Lab helper modules provided in the Qwiklabs environment:
# import emails
# import reports


def format_car(car: dict) -> str:
    """Given a car dictionary, returns a nicely formatted name."""
    return f"{car['car_make']} {car['car_model']} ({car['car_year']})"


def process_data(data: list[dict]) -> list[str]:
    """Analyzes car sales data, returning a list of three summary strings."""
    max_revenue = {"revenue": 0.0}
    max_sales = {"total_sales": 0}
    sales_by_year = defaultdict(int)

    for item in data:
        # Convert "$1234.56" string to float
        item_price = locale.atof(item["price"].strip("$"))
        item_revenue = item["total_sales"] * item_price

        if item_revenue > max_revenue["revenue"]:
            item_copy = dict(item)
            item_copy["revenue"] = item_revenue
            max_revenue = item_copy

        if item["total_sales"] > max_sales["total_sales"]:
            max_sales = item

        year = item["car"]["car_year"]
        sales_by_year[year] += item["total_sales"]

    popular_year, popular_year_sales = max(
        sales_by_year.items(), key=lambda pair: pair[1]
    )

    return [
        f"The {format_car(max_revenue['car'])} generated the most revenue: ${max_revenue['revenue']:.2f}",
        f"The {format_car(max_sales['car'])} had the most sales: {max_sales['total_sales']}",
        f"The most popular year was {popular_year} with {popular_year_sales} sales.",
    ]


def cars_dict_to_table(car_data: list[dict]) -> list[list]:
    """Turns the data in car_data into a list of lists for ReportLab Table."""
    table_data = [["ID", "Car", "Price", "Total Sales"]]
    for item in car_data:
        table_data.append(
            [item["id"], format_car(item["car"]), item["price"], item["total_sales"]]
        )
    return table_data
```

### Common Qwiklabs Module 3 Pitfalls
| Symptom / Error | Cause | Fix |
| :--- | :--- | :--- |
| `ValueError: could not convert string to float: '$13724.05'` | Forgot to strip the leading `$` sign from `item["price"]`. | Strip `$` before parsing: `float(item["price"].strip("$").replace(",", ""))` (or `locale.atof`). |
| PDF summary appears on one giant line | Joined PDF summary with `"\n"` instead of `"<br/>"`. | Use `"<br/>".join(summary)` for `reports.generate()` and `"\n".join(summary)` for `emails.generate()`. |
| `TypeError` when opening attachment | Opened the attachment file in text mode (`"r"`) instead of binary mode (`"rb"`). | Always read email attachments in binary mode: `open(path, "rb")`. |
| `popular_year` returns the highest *year number* (e.g. 2020) instead of highest *sales* | Called `max(sales_by_year)` (compares keys) instead of comparing values. | Use `max(sales_by_year.items(), key=lambda x: x[1])`. |

---

## 4. Hands-On Coding Practice & Solutions

### Exercise 1: Fix the Broken Email Attachment Script
Find and fix the **3 bugs** in this email snippet:

```python
# BROKEN CODE
import mimetypes
import smtplib
from email.message import EmailMessage

msg = EmailMessage()
msg["From"] = "bot@example.com"
msg["To"] = "ops@example.com"
msg["Subject"] = "Monthly Report"
msg.set_content("See attached report.")

mime_type = mimetypes.guess_type("/tmp/report.pdf")
maintype, subtype = mime_type.split("/")

with open("/tmp/report.pdf", "r") as f:
    msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename="report.pdf")

server = smtplib.SMTP("localhost")
server.send_message(msg)
```

<details>
<summary><b>View Solution 1</b></summary>

1. **Tuple Unpacking Bug:** `mimetypes.guess_type()` returns a 2-tuple `(type, encoding)`, e.g. `('application/pdf', None)`. You must unpack it: `mime_type, _ = mimetypes.guess_type(...)` before calling `.split("/", 1)`.
2. **Binary File Mode Bug:** PDFs are binary files; `open("/tmp/report.pdf", "r")` raises `UnicodeDecodeError`. Use `"rb"`.
3. **Resource Leak:** Close the SMTP connection cleanly with `server.quit()` or use `with smtplib.SMTP("localhost") as server:`.

```python
# FIXED CODE
import mimetypes
import os
import smtplib
from email.message import EmailMessage

msg = EmailMessage()
msg["From"] = "bot@example.com"
msg["To"] = "ops@example.com"
msg["Subject"] = "Monthly Report"
msg.set_content("See attached report.")

attachment_path = "/tmp/report.pdf"
mime_type, _ = mimetypes.guess_type(attachment_path)
maintype, subtype = (mime_type or "application/octet-stream").split("/", 1)

with open(attachment_path, "rb") as f:
    msg.add_attachment(
        f.read(),
        maintype=maintype,
        subtype=subtype,
        filename=os.path.basename(attachment_path),
    )

with smtplib.SMTP("localhost") as server:
    server.send_message(msg)
```
</details>

---

## 5. Quick Exam & CLI Reference

* **`EmailMessage()`:** Modern Python 3 class for building emails and attachments (`from email.message import EmailMessage`).
* **`mimetypes.guess_type(path)`:** Returns `(mime_type, encoding)` tuple; split `mime_type` with `.split("/", 1)`.
* **`smtplib.SMTP_SSL(host)`:** Connects securely over SSL/TLS; call `.login(user, password)`, `.send_message(msg)`, `.quit()`.
* **`reportlab.platypus`:** High-level PDF layout engine (`SimpleDocTemplate`, `Paragraph`, `Spacer`, `Table`).
* **`TableStyle` coordinates:** `(col, row)` where `(0, 0)` is top-left and `(-1, -1)` is bottom-right.
* **Verify generated PDF on Linux:** `ls -lh /tmp/cars.pdf` and `file /tmp/cars.pdf`.
