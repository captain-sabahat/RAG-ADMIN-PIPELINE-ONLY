"""
image_parser.py >>> PIL / Tesseract / GPT-4V (async)
---------------
Development-phase tool: extracts text from simple images using PIL (no OCR).
[DEPLOYMENT]: Use pytesseract or GPT-4 Vision for proper OCR.
[PRODUCTION]: Add async batch OCR, image validation, format conversion.
"""
from ..base_tool import BaseTool
from PIL import Image # Only loads image, does not OCR!

class ImageParser(BaseTool):
    def parse(self, file_path):
        try:
            with Image.open(file_path) as img:
                # [DEPLOYMENT]: Replace with actual OCR, e.g. pytesseract.image_to_string(img)
                return f"[image file loaded: {img.format}, size: {img.size}]"
        except Exception:
            raise
