"""No private photos needed: all image fixtures are generated in memory."""
import contextlib
import io
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("MPLBACKEND", "Agg")

from PIL import Image, ImageDraw, ImageFont
from exif import Image as ExifImage
from matplotlib import get_data_path, pyplot as plt
from source import definitions, functions
from source.functions import crop, filter_hsv, ocr_image
from source.image_util import rgb_to_hsv


class PhotoDateTests(unittest.TestCase):
    def test_crop_filter_and_color(self):
        image = Image.new("RGB", (2, 2), (0, 0, 255))
        image.putpixel((0, 0), (230, 128, 5))
        self.assertEqual(crop(image, (0, 0, 1, 2)).size, (1, 2))
        mask = filter_hsv(image, 26, 40, 50, 100, 50, 100)
        self.assertEqual(mask.getpixel((0, 0)), 0)
        self.assertNotEqual(mask.getpixel((1, 0)), 0)
        self.assertEqual(rgb_to_hsv(255, 0, 0), (0, 100, 100))

    def test_ocr_adapter(self):
        image = Image.new("RGB", (2, 2))
        with patch("source.functions.pytesseract.image_to_string", return_value="1995") as ocr:
            self.assertEqual(ocr_image(image), "1995")
            ocr.assert_called_once_with(image, config="--psm 11 -c tessedit_char_whitelist=0123456789")

    def test_ocr_real_synthetic_digits(self):
        image = Image.new("RGB", (500, 140), "white")
        ImageDraw.Draw(image).text((20, 15), "19950510", font=ImageFont.truetype(str(Path(get_data_path()) / "fonts/ttf/DejaVuSans.ttf"), 64), fill="black")
        self.assertIn("19950510", ocr_image(image).replace(" ", ""))

    def test_image_and_exif_entrypoints(self):
        with tempfile.TemporaryDirectory() as temp:
            paths = [Path(temp) / f"synthetic{i}.jpg" for i in range(3)]
            for path in paths:
                Image.new("RGB", (64, 48), (230, 128, 5)).save(path)
            with patch.object(definitions, "PHOTOS_RAW_DIR", temp), patch.object(functions, "PHOTOS_RAW_DIR", temp), patch.object(plt, "show"):
                runpy.run_module("source.main", run_name="__main__")
            plt.close("all")
            with patch.object(definitions, "PHOTOS_RAW_DIR", temp), patch("os.listdir", return_value=[path.name for path in paths]), contextlib.redirect_stdout(io.StringIO()):
                runpy.run_module("exif_editor.main", run_name="__main__")
            with open(paths[1], "rb") as handle:
                result = ExifImage(handle)
            self.assertEqual(result.datetime_original, "1995:05:10 12:00:00")
            self.assertEqual(int(result.orientation), 6)


if __name__ == "__main__":
    unittest.main()
