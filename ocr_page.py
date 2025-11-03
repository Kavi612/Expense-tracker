# ocr_page.py (corrected)
import streamlit as st
from PIL import Image
import numpy as np
import cv2
import pytesseract
import re
import pandas as pd
import os
from datetime import datetime

# If Windows, uncomment and set your tesseract path:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

DATA_FILE = "expenses.csv"
AMOUNT_REGEX = r"(?:₹|\$|Rs\.?|INR)?\s*([0-9]{1,3}(?:[,0-9]{0,3})*(?:\.\d{1,2})?)"

st.set_page_config(layout="wide")

def preprocess(pil_img, resize_factor=2):
    """Return an OpenCV grayscale thresholded image for OCR."""
    img = np.array(pil_img.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    # resize
    h, w = gray.shape
    new_w, new_h = int(w * resize_factor), int(h * resize_factor)
    gray = cv2.resize(gray, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    # denoise
    gray = cv2.medianBlur(gray, 3)

    # adaptive threshold
    thresh = cv2.adaptiveThreshold(gray, 255,
                                   cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 31, 9)
    return img, gray, thresh

def ocr_full_and_lines(cv_img):
    """Return full text plus list of lines (tesseract image_to_data)."""
    config = r'--oem 3 --psm 6'
    raw = pytesseract.image_to_string(cv_img, config=config)
    data = pytesseract.image_to_data(cv_img, config=config, output_type=pytesseract.Output.DICT)
    # Build lines from data
    lines = {}
    for i, text in enumerate(data.get('text', [])):
        text = str(text).strip()
        if not text:
            continue
        line_num = data.get('line_num', [])[i]
        lines.setdefault(line_num, []).append(text)
    joined_lines = [" ".join(lines[k]) for k in sorted(lines.keys())]
    return raw, joined_lines

def find_amount_keyword(lines):
    keywords = ["grand total", "amount due", "amount:", "amount", "total", "balance due", "grandtotal"]
    for line in reversed(lines):  # bottom-up
        low = line.lower()
        for kw in keywords:
            if kw in low:
                m = re.findall(AMOUNT_REGEX, line)
                if m:
                    return m[-1].replace(",", "")
    return None

def candidates_from_text(text):
    nums = re.findall(AMOUNT_REGEX, text)
    cleaned = []
    for n in nums:
        n_clean = n.replace(",", "")
        try:
            val = float(n_clean)
            cleaned.append(val)
        except:
            pass
    return sorted(list(set(cleaned)), reverse=True)  # largest first

def save_expense_row(amount, category, note, user=""):
    row = {
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "User": user,
        "Amount": float(amount),
        "Category": category,
        "Note": note
    }
    df_new = pd.DataFrame([row])
    if os.path.exists(DATA_FILE):
        df_new.to_csv(DATA_FILE, mode="a", index=False, header=False)
    else:
        df_new.to_csv(DATA_FILE, index=False)

# -------------------- Streamlit page --------------------
def show_ocr_page(t=None):
    """
    OCR page. Accepts optional translator `t`. If t is None, use identity translator.
    This makes the function safe to call as either show_ocr_page() or show_ocr_page(t).
    """
    # translator fallback
    translator = t if callable(t) else (lambda k: k)

    st.title(translator("🧾 Smart OCR — Receipt → Expense (improved)"))

    # derive logged-in user (if any)
    user_obj = st.session_state.get("user")
    if isinstance(user_obj, dict):
        user_name = user_obj.get("display_name") or user_obj.get("username") or ""
    else:
        user_name = user_obj or ""

    left, right = st.columns([1, 2])

    with left:
        st.info(translator("Upload a clear photo. If totals are at bottom, crop bottom using slider to improve accuracy."))
        uploaded = st.file_uploader(translator("Upload receipt image:"), type=["jpg", "jpeg", "png"])
        st.checkbox(translator("Show debug OCR lines"), key="debug_lines")
        crop_pc = st.slider(translator("Crop bottom (%) for OCR (0 = full image, 30 = bottom 30% only)"), 0, 80, 35)
        st.write(translator("If results poor: increase crop to focus on totals."))
        st.markdown("---")
        # allow overriding user (optional)
        manual_user = st.text_input(translator("User (optional):"), value=user_name)
        st.markdown("**" + translator("Detected amount/manual edit & save below") + "**")

    with right:
        placeholder = st.empty()  # placeholder for future / preview

    if not uploaded:
        st.info(translator("📤 Please upload a receipt image to start."))
        return

    # Preview original
    try:
        img = Image.open(uploaded)
    except Exception as e:
        st.error(translator(f"Failed to open image: {e}"))
        return

    st.image(img, caption=translator("Uploaded image (full)"), use_container_width=True)

    # Prepare cropping region (bottom crop_pc percent)
    w, h = img.size
    crop_height = int(h * crop_pc / 100) if crop_pc > 0 else h
    if crop_pc > 0:
        y1 = h - crop_height
        img_crop = img.crop((0, y1, w, h))
        st.image(img_crop, caption=f"{translator('Crop preview')}: bottom {crop_pc}%", use_container_width=True)
        pil_for_ocr = img_crop
    else:
        pil_for_ocr = img

    # Preprocess and show processed preview
    orig_cv, gray_cv, thresh_cv = preprocess(pil_for_ocr, resize_factor=2)
    st.subheader(translator("Processed (grayscale + threshold) preview"))
    st.image(thresh_cv, caption=translator("Processed image used for OCR"), use_container_width=True)

    if st.button(translator("🔍 Run OCR & Suggest Amount")):
        with st.spinner(translator("Running OCR...")):
            raw_text, lines = ocr_full_and_lines(thresh_cv)

        # Debug lines
        if st.session_state.get("debug_lines", False):
            st.subheader(translator("OCR - per-line output (debug)"))
            for i, l in enumerate(lines):
                st.write(f"{i+1:03d}: {l}")

        if not raw_text.strip():
            st.error(translator("❌ No text found. Try increasing crop or re-taking the photo (better lighting)."))
            return

        st.success(translator("✅ OCR complete"))
        st.subheader(translator("Extracted text (preview)"))
        st.text_area(translator("Extracted Text"), raw_text, height=220)

        # keyword search
        kw_amt = find_amount_keyword(lines)
        candidates = candidates_from_text(raw_text)

        st.subheader(translator("Amount detection"))
        if kw_amt:
            st.info(translator(f"Detected by keyword line: ₹{kw_amt}"))
        else:
            st.info(translator("No keyword-based line found."))

        # show candidate buttons
        chosen_amount = None
        if candidates:
            st.write(translator("Candidate amounts (largest first). Click to choose:"))
            cols = st.columns(3)
            for i, val in enumerate(candidates[:9]):
                c = cols[i % 3]
                if c.button(f"₹{val:.2f}", key=f"cand_{i}"):
                    chosen_amount = val

            # allow picking with selectbox if none pressed
            if chosen_amount is None:
                choices = [f"₹{x:.2f}" for x in candidates] + [translator("None")]
                sel = st.selectbox(translator("Or select from candidates:"), choices, index=0)
                if sel != translator("None"):
                    chosen_amount = float(sel.replace("₹", ""))
        else:
            st.write(translator("No numeric candidates found automatically."))

        # Final amount field: prefer kw_amt, else chosen, else blank for manual input
        if kw_amt:
            initial_val = kw_amt
        elif chosen_amount is not None:
            initial_val = f"{chosen_amount:.2f}"
        elif candidates:
            initial_val = f"{candidates[0]:.2f}"
        else:
            initial_val = ""

        st.markdown("### " + translator("Final amount (edit if needed)"))
        final_amt_str = st.text_input(translator("Amount (numbers only, e.g. 49.52):"), value=str(initial_val))
        # sanitize
        final_amt_clean = None
        if final_amt_str:
            final_amt_str_clean = re.sub(r"[^\d.]", "", final_amt_str)
            try:
                final_amt_clean = float(final_amt_str_clean)
            except:
                st.error(translator("Invalid amount format. Use numbers like 123.45"))

        # Category heuristic + edit
        st.markdown("---")
        st.subheader(translator("Category suggestion (edit if needed)"))
        lowtxt = raw_text.lower()
        suggested_cat = "General"
        if any(x in lowtxt for x in ["restaurant", "cafe", "food", "meal", "pizza", "dinner", "lunch"]):
            suggested_cat = "Food"
        elif any(x in lowtxt for x in ["petrol", "fuel", "diesel", "gas"]):
            suggested_cat = "Travel"
        elif any(x in lowtxt for x in ["pharmacy", "medical", "hospital"]):
            suggested_cat = "Health"
        cat = st.text_input(translator("Category:"), value=suggested_cat)

        note = st.text_area(translator("Note (optional):"), value=translator("Scanned via OCR"))

        if st.button(translator("➕ Add Expense to CSV")):
            if final_amt_clean is None:
                st.error(translator("Provide a valid numeric amount before adding."))
            else:
                try:
                    chosen_user = manual_user or user_name or ""
                    save_expense_row(final_amt_clean, cat, note, user=chosen_user)
                    st.success(translator(f"Saved expense ₹{final_amt_clean:.2f} — Category: {cat}"))
                    st.balloons()
                except Exception as e:
                    st.error(translator(f"Save failed: {e}"))

    # Helpful tips UI
    st.markdown("---")
    st.info(translator("Tips: (1) Crop the bottom if totals are at the end; (2) Use a straight, well-lit photo; (3) If watermark/text overlay, crop around total area."))

# If run directly
if __name__ == "__main__":
    show_ocr_page()
