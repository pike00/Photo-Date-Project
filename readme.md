# Photo Date Project

This project is dedicated to extracting the text from a series of scanned photos and storing it as exif data for easy classification. The photos were scanned using ScanMyPhotos.com with a resolution of 300 dpi. There are approximately 6000 photos in total to scan.

## Dependencies
Use Python 3.12 and install the system Tesseract OCR executable (available on PATH, or set `TESSERACT_CMD` to its executable path).

```sh
python -m venv venv
# Activate the environment for your platform, then:
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

`requirements.in` lists the five libraries actually imported by the project. The checked-in `requirements.txt` pins their resolved dependency graph. The old environment snapshot included unrelated TensorFlow, AWS CLI, packaging and notebook tools that are not imported here; they are intentionally excluded, rather than upgrading a second application environment. Refresh the lock with:

```sh
uv pip compile --upgrade --universal --python-version 3.12 requirements.in -o requirements.txt
```

Security note (2026-12-23): pip-audit reports [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) for Pillow 13.0.0 (latest released at this check); there is no released fix. The project does not call the vulnerable ImageMath divide/modulo operations. Recheck the advisory before the next lock refresh, and use trusted image inputs.

The tests use generated images only. The experimental image viewer reads the third file in `photos/raw/`; the EXIF editor rewrites the second file **in place**, so use copies when trying it.

## Photos

Included are >300 photos that can be used to test on. The photos **generally** have a date in orange text in the bottom corner. The dates may not be in the same absolute location because some photos were scanned upside down. This is fairly straightforward to implement once the OCR part of it is working.

## OCR

My overall strategy has been to load each file, crop in the image to a window slightly larger than where the date is (by trial-and-error), and then filter the image using HSV values to pick out that bright orange that really stands out to the human eye. Who knows if this is the best way, but I've tried contrast, brightness, color filtering with RGB (which is painfully difficult to pick a 'range of colors'...). So far HSV works the best.

Tesseract, while free and open source, is not programatically friendly for some reason. I could get it to read bits and pieces of the numbers, but nothing absolute or reliable.


