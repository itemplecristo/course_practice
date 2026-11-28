# Module 01: Manipulating Images with PIL / Pillow

**Course:** Google IT Automation with Python — Course 6: Automating Real-World Tasks with Python  
**Module:** Module 1 — Manipulating Images (APIs, External Libraries & Pillow)

---

## 1. Application Programming Interfaces (APIs) & Python Libraries

### Core Terminology
* **Application Programming Interface (API):** A defined set of contracts, functions, classes, and protocols that allow different pieces of software to communicate with one another without exposing internal implementation details.
* **Library vs. Module in Python:**
  * **Module:** A single `.py` file containing reusable functions, classes, and variables (e.g., `os.py`).
  * **Package:** A directory of Python modules containing an `__init__.py` file.
  * **Library:** A collection of related modules and packages published to solve a broader domain problem (e.g., image processing, HTTP requests, PDF generation).

### Standard Library vs. External Libraries
| Category | Description | Examples | Installation |
| :--- | :--- | :--- | :--- |
| **Python Standard Library** | Built directly into Python; available immediately after installing Python. | `os`, `sys`, `csv`, `json`, `re`, `pathlib`, `unittest` | None required (`import os`) |
| **External / Third-Party Libraries** | Developed by the community and hosted on **PyPI** (Python Package Index). | `Pillow` (PIL), `requests`, `reportlab`, `psutil` | Installed via `pip install <package>` |

### Designing & Understanding Good APIs
1. **Abstraction:** Hides complex low-level details (such as JPEG compression algorithms or byte-level image headers) behind clean, human-readable methods (`im.resize()`, `im.save()`).
2. **Consistency & Predictability:** Function names, parameter order, and return types follow intuitive conventions across the library.
3. **Semantic Versioning (`MAJOR.MINOR.PATCH` — e.g., `10.2.0`):**
   * **MAJOR (`10`):** Incompatible API changes (breaking changes).
   * **MINOR (`2`):** New functionality added in a backward-compatible manner.
   * **PATCH (`0`):** Backward-compatible bug fixes and security patches.
4. **Built-in Inspection Tools:**
   * `help(Image)` — Displays docstrings, methods, and parameter signatures inside the Python REPL.
   * `dir(Image)` — Lists all attributes and methods available on an object or module.

---

## 2. Python Imaging Library (PIL) & Pillow

### Why `Pillow` Is Imported as `PIL`
* The original **PIL (Python Imaging Library)** stopped receiving updates in 2011 and only supported Python 2.
* **Pillow** is the modern, actively maintained fork of PIL compatible with Python 3.
* To preserve backward compatibility with legacy code, you install **`Pillow`** via `pip`, but import it in Python using **`PIL`**:

```bash
# Install via pip (inside your virtual environment)
pip install Pillow
```

```python
# Import in Python code
from PIL import Image
```

### Core `PIL.Image` Operations

```python
from PIL import Image

# 1. Open an image file
im = Image.open("example.jpg")

# 2. Inspect image metadata
print(im.format)  # File format: 'JPEG', 'PNG', 'TIFF', etc.
print(im.size)    # Dimensions as a (width, height) tuple: e.g., (1920, 1080)
print(im.mode)    # Color mode: 'RGB', 'RGBA' (with alpha transparency), 'L' (grayscale), 'P' (palette), 'CMYK'

# 3. Resize an image (Note: takes a single tuple (width, height)!)
new_im = im.resize((640, 480))

# 4. Rotate an image (angle is in degrees COUNTER-CLOCKWISE by default)
rotated_im = im.rotate(90)   # 90° counter-clockwise (or 270° clockwise)
rotated_cw = im.rotate(270)  # 270° counter-clockwise == 90° clockwise

# 5. Convert color modes (CRITICAL before saving RGBA/LA/P images as JPEG)
rgb_im = im.convert("RGB")

# 6. Save an image (format inferred from extension, or explicitly passed as 2nd argument)
rgb_im.save("output.jpg")
rgb_im.save("/opt/icons/icon_name", "JPEG")  # Explicit format when filename has no extension
```

### Method Chaining
Because `im.rotate()`, `im.resize()`, and `im.convert()` each return a **new `Image` object** without mutating the original in place, you can chain operations cleanly on a single line:

```python
from PIL import Image

im = Image.open("example.tiff")
im.rotate(270).resize((128, 128)).convert("RGB").save("example_converted.jpeg", "JPEG")
```

---

## 3. Common Pitfalls & Troubleshooting in PIL / Pillow

| Error / Issue | Root Cause | Solution |
| :--- | :--- | :--- |
| `TypeError: Image.resize() takes 2 positional arguments but 3 were given` | Passing width and height as separate numbers: `im.resize(128, 128)` | Pass dimensions as a **tuple**: `im.resize((128, 128))` |
| `OSError: cannot write mode RGBA as JPEG` *(or `mode LA`, `mode P`)* | `.tiff` or `.png` images often include an alpha transparency channel (`RGBA` / `LA`) or palette (`P`), which the `JPEG` format does not support. | Call `.convert("RGB")` before calling `.save(..., "JPEG")`. |
| `PIL.UnidentifiedImageError: cannot identify image file '.../.DS_Store'` | `os.listdir()` includes hidden directory metadata files (like `.DS_Store`) or subdirectories. | Skip hidden files (`if filename.startswith("."): continue`) and check `os.path.isfile()`. |
| `KeyError: ' unknown file extension: '` | Saving a file without a `.jpg`/`.jpeg` extension in the filename without specifying the format argument. | Pass `"JPEG"` explicitly as the second argument: `im.save(out_path, "JPEG")`. |

---

## 4. Module 1 Qwiklabs Assessment Guide: *Scale and Convert Images using PIL*

### Scenario & Requirements
A company is updating its website and has a directory (`~/images/`) full of legacy `.tiff` icon files that have:
1. **No file extension** in their filenames (e.g., `ic_edit_location_black_48dp`).
2. **Wrong orientation:** Rotated 90° counter-clockwise.
3. **Wrong resolution:** `192x192` instead of `128x128`.
4. **Wrong format/mode:** `.tiff` (`LA` or `RGBA`) instead of `.jpeg` (`RGB`).

**Target Specification:**
* Read all images from `./images/` (or `~/images/`).
* Ignore hidden files like `.DS_Store`.
* Rotate each image **90° clockwise** (`rotate(270)` or `rotate(-90)`).
* Resize each image from `192x192` to **`128x128`** (`resize((128, 128))`).
* Convert to **`RGB`** (`convert("RGB")`).
* Save the processed images in **`/opt/icons/`** in **`JPEG`** format.

### Complete Production-Ready Script (`process_images.py`)

```python
#!/usr/bin/env python3
"""Batch-process legacy TIFF icons into 128x128 RGB JPEG icons."""

import os
from PIL import Image

SOURCE_DIR = os.path.expanduser("~/images")
DEST_DIR = "/opt/icons"


def process_directory(source_dir: str = SOURCE_DIR, dest_dir: str = DEST_DIR) -> int:
    """Rotates, resizes, converts to RGB, and saves all images as JPEG."""
    os.makedirs(dest_dir, exist_ok=True)
    processed_count = 0

    for filename in os.listdir(source_dir):
        # 1. Skip hidden files such as .DS_Store
        if filename.startswith("."):
            continue

        src_path = os.path.join(source_dir, filename)
        if not os.path.isfile(src_path):
            continue

        # 2. Strip any existing extension if required, or keep original base name
        base_name = os.path.splitext(filename)[0]
        dest_path = os.path.join(dest_dir, base_name)

        # 3. Open, transform, and save as JPEG
        with Image.open(src_path) as im:
            (
                im.rotate(270)
                .resize((128, 128))
                .convert("RGB")
                .save(dest_path, "JPEG")
            )
            processed_count += 1

    return processed_count


if __name__ == "__main__":
    count = process_directory()
    print(f"Successfully processed {count} images into {DEST_DIR}")
```

### Verification Snippet (Checking Output Image Format & Size)
After running your script in the lab, verify a converted image in Python:

```python
from PIL import Image

img = Image.open("/opt/icons/ic_edit_location_black_48dp")
print(img.format, img.size, img.mode)
# Expected output: JPEG (128, 128) RGB
```

---

## 5. Hands-On Coding Practice & Solutions

### Exercise 1: Fix the Broken Pillow Script (Bug Hunt)
The script below has **4 common bugs** when processing `.png` files into `.jpeg` thumbnails. Identify and fix them:

```python
# BROKEN CODE
import PIL

for file in os.listdir("photos"):
    im = Image.open(file)
    im.resize(256, 256)
    im.save("thumbs/" + file, "JPEG")
```

<details>
<summary><b>View Solution 1</b></summary>

1. **Import Error:** `import PIL` does not bring `Image` into scope (and `os` was not imported). Use `import os` and `from PIL import Image`.
2. **Path Resolution:** `Image.open(file)` looks in the current working directory instead of `"photos/"`. Use `os.path.join("photos", file)`.
3. **Tuple & Return Value:** `im.resize(256, 256)` fails because `resize()` requires a single `(256, 256)` tuple, AND `resize()` returns a new `Image` object rather than modifying `im` in place.
4. **Color Mode Conversion:** `.png` files often have an `RGBA` alpha channel; saving as `"JPEG"` without `.convert("RGB")` raises `OSError: cannot write mode RGBA as JPEG`.

```python
# FIXED CODE
import os
from PIL import Image

os.makedirs("thumbs", exist_ok=True)

for file in os.listdir("photos"):
    if file.startswith("."):
        continue
    src_path = os.path.join("photos", file)
    out_name = os.path.splitext(file)[0] + ".jpg"
    out_path = os.path.join("thumbs", out_name)

    with Image.open(src_path) as im:
        im.resize((256, 256)).convert("RGB").save(out_path, "JPEG")
```
</details>

---

### Exercise 2: Thumbnail Generator (`Image.thumbnail` vs. `Image.resize`)
* `im.resize((width, height))` forces the exact dimensions (stretching the image if the aspect ratio differs) and **returns a new `Image`**.
* `im.thumbnail((max_width, max_height))` preserves the original **aspect ratio** so the image fits inside the bounding box and **modifies `im` in-place** (returns `None`).

```python
from PIL import Image

with Image.open("landscape_4000x2000.jpg") as im:
    im.thumbnail((400, 400))  # Modifies in-place, preserving 2:1 aspect ratio
    print(im.size)            # (400, 200)
    im.save("landscape_thumb.jpg")
```

---

## 6. Quick Exam & CLI Reference

* **Install Pillow in virtual environment:** `pip install Pillow`
* **Check Linux file type from terminal:** `file /opt/icons/ic_edit_location_black_48dp`
* **Unpack lab `.zip` archive:** `unzip images.zip` or `tar -xzvf images.tar.gz`
* **Grant script executable permissions:** `chmod +x process_images.py`
* **Counter-clockwise vs. Clockwise in `im.rotate()`:**
  * `im.rotate(90)` = 90° counter-clockwise
  * `im.rotate(180)` = upside down
  * `im.rotate(270)` or `im.rotate(-90)` = 90° clockwise
