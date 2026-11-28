"""Module 01: Manipulating Images with PIL / Pillow
Course practice implementation, code examples, and Qwiklabs assessment solutions.

Covers:
1. Semantic Versioning (MAJOR.MINOR.PATCH) for APIs & external libraries
2. Filtering valid image files (skipping hidden files like .DS_Store)
3. Inspecting image metadata (format, size, mode) with PIL.Image
4. Chaining transformations: rotate(), resize(), convert("RGB"), save()
5. In-place aspect-ratio-preserving thumbnails with thumbnail()
6. Qwiklabs Module 1 Lab: Batch-converting legacy TIFF icons to 128x128 RGB JPEGs
"""

import os
from pathlib import Path
from typing import Any

try:
    from PIL import Image as PILImage
except ImportError:
    PILImage = None


def example_function() -> bool:
    """Sample starting function for Module 01."""
    return True


def _get_image_module(image_module: Any = None) -> Any:
    """Return the provided PIL.Image module (or mock) or raise a helpful ImportError."""
    mod = image_module or PILImage
    if mod is None:
        raise ImportError(
            "Pillow is required for image operations. Install it with: "
            ".venv/bin/pip install Pillow"
        )
    return mod


# ==============================================================================
# Example 1: Semantic Versioning Parser (APIs & External Libraries)
# ==============================================================================
def parse_semver(version_str: str) -> dict[str, int]:
    """Parse a semantic version string ('MAJOR.MINOR.PATCH') into integers.

    Example:
        >>> parse_semver("10.2.0")
        {'major': 10, 'minor': 2, 'patch': 0}
    """
    parts = version_str.strip().lstrip("vV").split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise ValueError(
            f"Invalid semantic version '{version_str}'. Expected 'MAJOR.MINOR.PATCH'."
        )
    return {
        "major": int(parts[0]),
        "minor": int(parts[1]),
        "patch": int(parts[2]),
    }


# ==============================================================================
# Example 2: Filtering Hidden System Files (e.g., .DS_Store)
# ==============================================================================
def is_valid_image_filename(filename: str) -> bool:
    """Return True if filename is not empty and not a hidden file (like .DS_Store).

    In Qwiklabs Module 1, os.listdir() often includes '.DS_Store', which causes
    PIL.UnidentifiedImageError if passed to Image.open().
    """
    name = os.path.basename(filename.strip())
    return bool(name) and not name.startswith(".")


# ==============================================================================
# Example 3: Inspecting Image Metadata (.format, .size, .mode)
# ==============================================================================
def inspect_image_metadata(
    image_path: str | Path, image_module: Any = None
) -> dict[str, Any]:
    """Open an image and return its format, (width, height) size, and color mode.

    Example output:
        {'format': 'JPEG', 'size': (128, 128), 'mode': 'RGB'}
    """
    img_mod = _get_image_module(image_module)
    with img_mod.open(image_path) as im:
        return {
            "format": im.format,
            "size": im.size,
            "mode": im.mode,
        }


# ==============================================================================
# Example 4: Single-Image Method Chaining (rotate -> resize -> convert -> save)
# ==============================================================================
def transform_and_save_image(
    src_path: str | Path,
    dest_path: str | Path,
    rotate_degrees: int = 270,
    size: tuple[int, int] = (128, 128),
    mode: str = "RGB",
    output_format: str = "JPEG",
    image_module: Any = None,
) -> Path:
    """Open an image, rotate counter-clockwise, resize, convert color mode, and save.

    Notes:
        - rotate(270) rotates 270° counter-clockwise (which equals 90° clockwise).
        - resize((width, height)) requires a single (width, height) tuple.
        - convert('RGB') strips alpha/palette channels so JPEG saving succeeds.
    """
    img_mod = _get_image_module(image_module)
    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)

    with img_mod.open(src_path) as im:
        (
            im.rotate(rotate_degrees)
            .resize(size)
            .convert(mode)
            .save(str(dest), output_format)
        )
    return dest


# ==============================================================================
# Example 5: Aspect-Ratio-Preserving Thumbnail (im.thumbnail vs. im.resize)
# ==============================================================================
def generate_thumbnail(
    src_path: str | Path,
    dest_path: str | Path,
    max_size: tuple[int, int] = (256, 256),
    image_module: Any = None,
) -> tuple[int, int]:
    """Create an aspect-ratio-preserving thumbnail and return its final (width, height).

    Unlike im.resize(), im.thumbnail() modifies the image IN-PLACE and preserves
    the original aspect ratio so that it fits within max_size.
    """
    img_mod = _get_image_module(image_module)
    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)

    with img_mod.open(src_path) as im:
        im.thumbnail(max_size)
        rgb_im = im.convert("RGB")
        rgb_im.save(str(dest), "JPEG")
        return rgb_im.size


# ==============================================================================
# Example 6: Qwiklabs Module 1 Lab Solution - Batch Process Icons
# ==============================================================================
def batch_process_icons(
    source_dir: str | Path,
    dest_dir: str | Path = "/opt/icons",
    rotate_degrees: int = 270,
    size: tuple[int, int] = (128, 128),
    output_format: str = "JPEG",
    image_module: Any = None,
) -> list[Path]:
    """Batch-convert legacy TIFF icons in source_dir and save as JPEGs in dest_dir.

    Implements the Course 6 Module 1 Qwiklabs graded lab specification:
      1. Iterates over all files in source_dir.
      2. Skips hidden files (such as .DS_Store) and subdirectories.
      3. Rotates each image 90° clockwise (270° counter-clockwise).
      4. Resizes from 192x192 to 128x128.
      5. Converts from LA/RGBA/TIFF to RGB.
      6. Saves in dest_dir (e.g. /opt/icons/) in JPEG format.
    """
    img_mod = _get_image_module(image_module)
    src_root = Path(source_dir)
    dst_root = Path(dest_dir)
    dst_root.mkdir(parents=True, exist_ok=True)

    saved_files: list[Path] = []

    for filename in sorted(os.listdir(src_root)):
        if not is_valid_image_filename(filename):
            continue

        src_file = src_root / filename
        if not src_file.is_file():
            continue

        base_name = os.path.splitext(filename)[0]
        dest_file = dst_root / base_name

        transform_and_save_image(
            src_path=src_file,
            dest_path=dest_file,
            rotate_degrees=rotate_degrees,
            size=size,
            mode="RGB",
            output_format=output_format,
            image_module=img_mod,
        )
        saved_files.append(dest_file)

    return saved_files


if __name__ == "__main__":
    print("--- 1. Semantic Versioning Example ---")
    version_info = parse_semver("10.2.0")
    print(f"Pillow version 10.2.0 -> {version_info}")

    print("\n--- 2. Filtering Hidden System Files ---")
    sample_files = [".DS_Store", "ic_add_location_black_48dp", "ic_edit_location.tiff"]
    valid_files = [f for f in sample_files if is_valid_image_filename(f)]
    print(f"Input:  {sample_files}")
    print(f"Filtered: {valid_files}")

    print("\n--- 3. PIL / Pillow Pipeline Check ---")
    if PILImage is not None:
        print("Pillow is installed and ready!")
    else:
        print(
            "Pillow is not currently installed in .venv. "
            "All functions can still be tested with mocks in pytest."
        )
