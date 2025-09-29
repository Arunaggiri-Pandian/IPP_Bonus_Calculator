from __future__ import annotations
import io
import json
import re
from decimal import Decimal
from typing import Optional, Tuple

try:
    from google import genai
    from google.genai import types as genai_types
except Exception:  # optional dependency
    genai = None
    genai_types = None

from pypdf import PdfReader
from ..config import GEMINI_MODEL_NAME

MIME_IMAGE = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
    ".tif": "image/tiff",
    ".tiff": "image/tiff",
}

def _guess_mime(filename: str) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        return "application/pdf"
    for ext, mime in MIME_IMAGE.items():
        if name.endswith(ext):
            return mime
    return "application/octet-stream"

def get_client() -> Optional["genai.Client"]:
    if genai is None:
        return None
    try:
        return genai.Client()
    except Exception:
        return None

def _clean_number(s: str) -> Optional[Decimal]:
    s = s.replace(",", "").replace("$", "").replace("USD", "").strip()
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    if not m:
        return None
    try:
        return Decimal(m.group(0))
    except Exception:
        return None

def _fallback_extract_with_pypdf(file_bytes: bytes) -> Optional[Decimal]:
    """Find the line containing 'TOTAL GROSS' and return the last number on that line."""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        text = "\n".join((p.extract_text() or "") for p in reader.pages)
        for raw_line in text.splitlines():
            line = raw_line.strip()
            u = line.upper()
            if "TOTAL GROSS" in u:
                nums = re.findall(r"-?\d{1,3}(?:,\d{3})*(?:\.\d+)?", line)
                if nums:
                    return _clean_number(nums[-1])  # YTD tends to be last number on that row
        return None
    except Exception:
        return None

def extract_ytd_total_gross_details(file_bytes: bytes, filename: str) -> Tuple[Optional[Decimal], str]:
    """
    Try Gemini first (structured JSON asking for TOTAL GROSS YTD); fall back to pypdf scan.
    Returns (value, method) where method ∈ {"gemini", "pypdf", "none"}.
    """
    # --- Gemini attempt ---
    client = get_client()
    if client is not None:
        prompt = (
            "You are parsing a payslip that has columns like 'CURRENT' and 'YTD'. "
            "Find the row labeled exactly 'TOTAL GROSS' (case-insensitive). "
            "Return the number that appears under the 'YTD' column for that row. "
            "If both 'CURRENT' and 'YTD' are present on the line, choose the YTD value "
            "(usually the last number on the 'TOTAL GROSS' line). "
            "Respond STRICTLY as compact JSON with one field 'ytd_total_gross', "
            'for example: {\"ytd_total_gross\": \"118349.48\"}. '
            "If you cannot find it, respond exactly as: {\"ytd_total_gross\": null}"
        )
        try:
            part = genai_types.Part.from_bytes(file_bytes, mime_type=_guess_mime(filename)) if genai_types else file_bytes
            resp = client.models.generate_content(
                model=GEMINI_MODEL_NAME,
                contents=[prompt, part],
                config=genai_types.GenerateContentConfig(response_mime_type="application/json") if genai_types else None,
            )
            text = resp.text if hasattr(resp, "text") else str(resp)
            m = re.search(r"\{.*\}", text, re.DOTALL)
            if m:
                obj = json.loads(m.group(0))
                val = obj.get("ytd_total_gross")
                if val is not None:
                    num = _clean_number(str(val))
                    if num is not None:
                        return num, "gemini"
        except Exception:
            pass  # fall through

    # --- pypdf fallback ---
    num = _fallback_extract_with_pypdf(file_bytes)
    if num is not None:
        return num, "pypdf"
    return None, "none"

# Backward-compatible simple API:
def extract_ytd_total_gross(file_bytes: bytes, filename: str) -> Optional[Decimal]:
    val, _ = extract_ytd_total_gross_details(file_bytes, filename)
    return val