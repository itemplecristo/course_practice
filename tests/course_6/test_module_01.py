"""Unit tests for Module 01: Manipulating Images with PIL / Pillow."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock

from course_6_automating_real_world_tasks.modules.module_01_manipulating_images.practice import (
    batch_process_icons,
    example_function,
    generate_thumbnail,
    inspect_image_metadata,
    is_valid_image_filename,
    parse_semver,
    transform_and_save_image,
)


def _build_mock_image_module():
    """Create a chainable mock of PIL.Image for unit testing without disk codecs."""
    mock_module = MagicMock()
    mock_img = MagicMock()
    mock_img.format = "TIFF"
    mock_img.size = (192, 192)
    mock_img.mode = "LA"

    # Support context manager: with Image.open(...) as im:
    mock_img.__enter__.return_value = mock_img
    mock_img.__exit__.return_value = False

    # Support method chaining: im.rotate().resize().convert().save()
    mock_img.rotate.return_value = mock_img
    mock_img.resize.return_value = mock_img
    mock_img.convert.return_value = mock_img

    def _thumbnail(max_size):
        mock_img.size = (max_size[0], max_size[1] // 2)

    mock_img.thumbnail.side_effect = _thumbnail
    mock_module.open.return_value = mock_img
    return mock_module, mock_img


class TestModule01(unittest.TestCase):
    def test_example(self):
        self.assertTrue(example_function())

    def test_parse_semver(self):
        self.assertEqual(parse_semver("10.2.0"), {"major": 10, "minor": 2, "patch": 0})
        self.assertEqual(parse_semver("v2.15.3"), {"major": 2, "minor": 15, "patch": 3})
        with self.assertRaises(ValueError):
            parse_semver("10.2")

    def test_is_valid_image_filename(self):
        self.assertFalse(is_valid_image_filename(".DS_Store"))
        self.assertFalse(is_valid_image_filename(".gitignore"))
        self.assertFalse(is_valid_image_filename(""))
        self.assertTrue(is_valid_image_filename("ic_edit_location_black_48dp"))
        self.assertTrue(is_valid_image_filename("photo.tiff"))

    def test_inspect_image_metadata(self):
        mock_mod, _ = _build_mock_image_module()
        meta = inspect_image_metadata("dummy_icon", image_module=mock_mod)
        self.assertEqual(meta, {"format": "TIFF", "size": (192, 192), "mode": "LA"})

    def test_transform_and_save_image(self):
        mock_mod, mock_img = _build_mock_image_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            dest = Path(tmpdir) / "icons" / "ic_launch"
            result = transform_and_save_image(
                src_path="source_icon",
                dest_path=dest,
                rotate_degrees=270,
                size=(128, 128),
                mode="RGB",
                output_format="JPEG",
                image_module=mock_mod,
            )
            self.assertEqual(result, dest)
            mock_img.rotate.assert_called_once_with(270)
            mock_img.resize.assert_called_once_with((128, 128))
            mock_img.convert.assert_called_once_with("RGB")
            mock_img.save.assert_called_once_with(str(dest), "JPEG")

    def test_generate_thumbnail(self):
        mock_mod, mock_img = _build_mock_image_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            dest = Path(tmpdir) / "thumb.jpg"
            new_size = generate_thumbnail(
                src_path="landscape.jpg",
                dest_path=dest,
                max_size=(400, 400),
                image_module=mock_mod,
            )
            mock_img.thumbnail.assert_called_once_with((400, 400))
            self.assertEqual(new_size, (400, 200))

    def test_batch_process_icons_skips_hidden_files(self):
        mock_mod, mock_img = _build_mock_image_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "images"
            dst_dir = Path(tmpdir) / "opt_icons"
            src_dir.mkdir()

            # Create fake files including .DS_Store
            (src_dir / ".DS_Store").write_text("metadata")
            (src_dir / "ic_add_location").write_text("fake_tiff_1")
            (src_dir / "ic_edit_location.tiff").write_text("fake_tiff_2")

            processed = batch_process_icons(
                source_dir=src_dir,
                dest_dir=dst_dir,
                image_module=mock_mod,
            )

            self.assertEqual(
                [p.name for p in processed],
                ["ic_add_location", "ic_edit_location"],
            )
            self.assertEqual(mock_img.save.call_count, 2)


if __name__ == "__main__":
    unittest.main()
