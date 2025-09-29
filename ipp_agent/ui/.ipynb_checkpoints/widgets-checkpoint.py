from __future__ import annotations
from decimal import Decimal, InvalidOperation
import streamlit as st

from ..config import RATING_OPTIONS

def rating_input() -> tuple[str, Decimal]:
    """Return (rating_label, meets_modifier_pct).

    If rating == Meets Expectations, show slider (100–120). Otherwise returns 100.
    """
    rating = st.selectbox("Performance Rating", options=RATING_OPTIONS, index=2)
    meets_modifier_pct = Decimal("100")
    if rating == "Meets Expectations":
        meets = st.slider(
            "Meets Expectations – Individual Modifier (%)",
            min_value=100, max_value=120, value=110, step=1,
            help="Choose between 100% and 120% when rating is 'Meets'.",
        )
        meets_modifier_pct = Decimal(str(meets))
    return rating, meets_modifier_pct

def percent_input(label: str, default: str = "10") -> Decimal:
    try:
        txt = st.text_input(label, value=default)
        return Decimal(txt.replace("%", "").strip())
    except (InvalidOperation, AttributeError):
        st.error(f"Invalid percentage for '{label}'.")
        st.stop()