from __future__ import annotations
from decimal import Decimal
import os

# Company-level modifier is fixed for the year.
COMPANY_MODIFIER = Decimal("0.939")  # 93.9%

# Rating options and default individual modifiers (in % values)
RATING_OPTIONS = [
    "Significantly Exceeds Expectations",
    "Exceeds Expectations",
    "Meets Expectations",
    "Needs Improvement",
    "Does Not Meet Expectations",
]

INDIVIDUAL_MODIFIERS = {
    "Significantly Exceeds Expectations": Decimal("200"),
    "Exceeds Expectations": Decimal("140"),
    # "Meets" is variable 100–120, handled in UI layer
    "Needs Improvement": Decimal("35"),
    "Does Not Meet Expectations": Decimal("0"),
}

APP_TITLE = "IPP Bonus Calculator | ipp_agent"

# Gemini model name (override with env if needed)
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-2.5-pro")