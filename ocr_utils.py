# ocr_utils.py
from PIL import Image
import pytesseract
import re

# If Windows and tesseract not on PATH, set:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_text_from_image(image_file):
    # image_file is file-like object (streamlit uploader)
    image = Image.open(image_file).convert('RGB')
    text = pytesseract.image_to_string(image, lang='eng+tam')  # include tamil if tesseract traineddata available
    return text

def extract_amount_from_text(text):
    # Very simple regex to find rupee amounts like 1,234.56 or ₹123 or 1234
    candidates = re.findall(r'₹\s*[0-9,]+(?:\.[0-9]{1,2})?|[0-9]+(?:,[0-9]{3})*(?:\.[0-9]{1,2})?', text)
    # Filter plausible values
    amounts = []
    for c in candidates:
        s = c.replace('₹','').replace(',','').strip()
        try:
            val = float(s)
            if val>0:
                amounts.append(val)
        except:
            continue
    return amounts[0] if amounts else None
