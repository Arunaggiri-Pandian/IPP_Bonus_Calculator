from __future__ import annotations

# --- Make project root importable when running from app/ folder ---
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from decimal import Decimal, InvalidOperation
from typing import Optional
import re
import streamlit as st

from ipp_agent.config import APP_TITLE, COMPANY_MODIFIER, INDIVIDUAL_MODIFIERS
from ipp_agent.calc import compute_total_fy25_wages, compute_bonus
from ipp_agent.extract.gemini_parser import (
    extract_ytd_total_gross,              # backward compat
    extract_ytd_total_gross_details,      # returns (value, method)
)
from ipp_agent.ui.widgets import rating_input, percent_input

# ---------------------------
# Page & Styles
# ---------------------------
st.set_page_config(page_title=APP_TITLE, page_icon="💰", layout="centered")
st.title("💰 IPP Bonus Calculator")
st.caption("Estimate your IPP bonus with transparent math.")

# Lightweight CSS for nicer cards / labels
st.markdown(
    """
    <style>
      .help-hint { color:#64748b; font-size:0.9rem; margin-top:2px; }
      .input-note { color:#475569; font-size:0.9rem; }
      .kv-card {
        border: 1px solid #e5e7eb; border-radius: 14px;
        padding: 16px 18px; background: #f8fafc;
      }
      .kv-row { display:flex; justify-content:space-between; padding: 6px 0; }
      .kv-key { color:#64748b; font-weight:600; }
      .kv-val { color:#0f172a; font-weight:700; }
      .kv-strong { font-size:1.2rem; font-weight:800; }
      .pill {
        display:inline-block; padding:2px 10px; border-radius:999px;
        background:#eef2ff; color:#3730a3; font-size:0.85rem; font-weight:600;
      }
      .section-label { color:#334155; font-weight:700; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------
# Sidebar
# ---------------------------
with st.sidebar:
    st.header("Options")
    use_auto = st.toggle("Auto-extract YTD via Gemini 2.5 Pro", value=False)
    debug_extract = st.toggle("Show extraction debug", value=False)

    if use_auto:
        st.caption("Allowed file types: PDF or image (PNG/JPG/WebP/TIFF/BMP)")
        f_aug_2024 = st.file_uploader(
            "Aug 2024 payslip (last pay period of Aug 2024)",
            type=["pdf", "png", "jpg", "jpeg", "webp", "bmp", "tif", "tiff"],
            key="aug2024",
        )
        f_dec_2024 = st.file_uploader(
            "Dec 2024 payslip (final 2024 payslip)",
            type=["pdf", "png", "jpg", "jpeg", "webp", "bmp", "tif", "tiff"],
            key="dec2024",
        )
        f_aug_2025 = st.file_uploader(
            "Aug 2025 payslip (last pay period of Aug 2025)",
            type=["pdf", "png", "jpg", "jpeg", "webp", "bmp", "tif", "tiff"],
            key="aug2025",
        )

    st.divider()
    st.caption(
        "Privacy: files are processed in-memory. When enabled, auto-extraction "
        "sends files to your configured Gemini endpoint."
    )
    st.write("Developed by **Arun**")

with st.expander("About this tool", expanded=False):
    st.markdown(
        """
        **How it works**
        1) FY25 wages from three payslips (Aug 2024, Dec 2024-final, Aug 2025).  
        2) Bonus = FY25 Wages × Bonus Target × 93.9% × Individual Modifier.
        """
    )

# ---------------------------
# Helper: friendly parsing preview for manual inputs
# ---------------------------
_CURRENCY_RE = re.compile(r"-?\d{1,3}(?:,\d{3})*(?:\.\d+)?|-?\d+(?:\.\d+)?")

def try_parse_currency(s: str) -> Optional[Decimal]:
    if not s or not s.strip():
        return None
    cleaned = s.replace(",", "").replace("$", "").replace("USD", "").strip()
    m = _CURRENCY_RE.search(cleaned)
    if not m:
        return None
    try:
        return Decimal(m.group(0))
    except Exception:
        return None

def input_with_hint(label: str, placeholder: str, help_text: str, key: str) -> tuple[str, Optional[Decimal]]:
    raw = st.text_input(label, placeholder=placeholder, key=key, help=help_text)
    val = try_parse_currency(raw)
    if raw:
        if val is not None:
            st.caption(f"✔ Interpreted as **${val:,.2f}**", help="Commas and $ are OK. We'll parse them out.")
        else:
            st.caption("✖ Not a valid number yet. Example: 74,234.64 or $74,234.64", help="Digits only, optional commas & decimal.")
    return raw, val

# ---------------------------
# Inputs
# ---------------------------
st.subheader("1) Inputs")

colA, colB = st.columns(2)
with colA:
    rating, meets_modifier_pct = rating_input()
with colB:
    bonus_target_pct = percent_input("Bonus Target (%)", default="10")
    if bonus_target_pct <= 0:
        st.error("Bonus target must be positive.")
        st.stop()

st.markdown("---")

if not use_auto:
    st.markdown("#### Enter your three **YTD Total Gross** values")
    st.markdown(
        """
        <div class="input-note">
        These come from your payslips. You can type raw numbers or include <code>$</code> and commas.
        We accept formats like <code>74234.64</code>, <code>74,234.64</code>, or <code>$74,234.64</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        ytd_aug_2024_str, ytd_aug_2024_preview = input_with_hint(
            label="YTD Total Gross — Aug 2024",
            placeholder="e.g., 74,234.64 or $74,234.64",
            help_text="From the payslip covering the last pay period of August 2024.",
            key="ytd_aug_2024",
        )
    with col2:
        ytd_dec_2024_str, ytd_dec_2024_preview = input_with_hint(
            label="YTD Total Gross — Dec 2024 (final)",
            placeholder="e.g., 118,349.48",
            help_text="From the **final** payslip of the 2024 calendar year.",
            key="ytd_dec_2024",
        )
    with col3:
        ytd_aug_2025_str, ytd_aug_2025_preview = input_with_hint(
            label="YTD Total Gross — Aug 2025",
            placeholder="e.g., 91,494.18",
            help_text="From the payslip covering the last pay period of August 2025.",
            key="ytd_aug_2025",
        )

# ---------------------------
# Calculate
# ---------------------------
if st.button("Calculate Bonus", use_container_width=True):
    # Individual modifier
    individual_modifier_pct = (
        meets_modifier_pct if rating == "Meets Expectations"
        else INDIVIDUAL_MODIFIERS.get(rating, Decimal("0"))
    )

    # Gather YTD values
    try:
        if use_auto:
            missing = [name for name, f in [
                ("Aug 2024", f_aug_2024),
                ("Dec 2024 (final)", f_dec_2024),
                ("Aug 2025", f_aug_2025),
            ] if f is None]
            if missing:
                st.error(f"Please upload payslips for: {', '.join(missing)}.")
                st.stop()

            ytd_aug_2024, m1 = extract_ytd_total_gross_details(f_aug_2024.read(), f_aug_2024.name)
            ytd_dec_2024, m2 = extract_ytd_total_gross_details(f_dec_2024.read(), f_dec_2024.name)
            ytd_aug_2025, m3 = extract_ytd_total_gross_details(f_aug_2025.read(), f_aug_2025.name)

            if debug_extract:
                with st.expander("Extraction debug"):
                    st.write(f"Aug 2024 → {ytd_aug_2024} (method: {m1})")
                    st.write(f"Dec 2024 → {ytd_dec_2024} (method: {m2})")
                    st.write(f"Aug 2025 → {ytd_aug_2025} (method: {m3})")

            if any(v is None for v in [ytd_aug_2024, ytd_dec_2024, ytd_aug_2025]):
                st.warning("Auto-extraction could not find 'YTD Total Gross' in one or more payslips. Switch to manual entry.")
                st.stop()
        else:
            # Use previews if available, otherwise parse on submit
            ytd_aug_2024 = ytd_aug_2024_preview or try_parse_currency(ytd_aug_2024_str)
            ytd_dec_2024 = ytd_dec_2024_preview or try_parse_currency(ytd_dec_2024_str)
            ytd_aug_2025 = ytd_aug_2025_preview or try_parse_currency(ytd_aug_2025_str)

            # Validate presence
            if any(v is None for v in [ytd_aug_2024, ytd_dec_2024, ytd_aug_2025]):
                st.error("Please enter valid amounts for all three YTD inputs (e.g., 74,234.64).")
                st.stop()

        # Sanity rules
        if ytd_dec_2024 < ytd_aug_2024:
            st.error("Dec 2024 YTD cannot be less than Aug 2024 YTD.")
            st.stop()
        if ytd_aug_2025 <= 0:
            st.error("Aug 2025 YTD must be positive.")
            st.stop()

    except (InvalidOperation, AttributeError):
        st.error("One or more YTD inputs are invalid. Please enter numbers like 12345.67.")
        st.stop()

    # Engine
    sep_dec_2024, total_fy25 = compute_total_fy25_wages(ytd_aug_2024, ytd_dec_2024, ytd_aug_2025)
    bonus = compute_bonus(total_fy25, bonus_target_pct, individual_modifier_pct)

    # Metrics row
    st.subheader("2) Results")
    c1, c2, c3 = st.columns(3)
    c1.metric("Sep–Dec 2024 Earnings", f"${sep_dec_2024:,.2f}")
    c2.metric("Total FY25 Wages (used)", f"${total_fy25:,.2f}")
    c3.metric("Company Modifier", f"{(COMPANY_MODIFIER*100):.1f}%")

    # Pretty summary card
    st.markdown("### Summary")
    st.markdown(
        f"""
        <div class="kv-card">
          <div class="kv-row"><div class="kv-key">Performance Rating</div><div class="kv-val">{rating}</div></div>
          <div class="kv-row"><div class="kv-key">Individual Modifier</div><div class="kv-val">{individual_modifier_pct:.0f}%</div></div>
          <div class="kv-row"><div class="kv-key">Bonus Target</div><div class="kv-val">{bonus_target_pct:.2f}%</div></div>
          <div class="kv-row"><div class="kv-key">Final Bonus Payout</div><div class="kv-val kv-strong">${bonus:,.2f}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Show calculation details"):
        st.code(
            f"""
            Inputs:
              Aug 2024 YTD Gross   = ${ytd_aug_2024:,.2f}
              Dec 2024 YTD Gross   = ${ytd_dec_2024:,.2f}
              Aug 2025 YTD Gross   = ${ytd_aug_2025:,.2f}

            Step A — FY Wages:
              Sep–Dec 2024 = Dec 2024 YTD - Aug 2024 YTD = ${sep_dec_2024:,.2f}
              Total FY25   = (Sep–Dec 2024) + Aug 2025 YTD = ${total_fy25:,.2f}

            Step B — Bonus:
              Bonus = Total FY25 × (Bonus Target/100) × 0.939 × (Individual/100)
                    = ${total_fy25:,.2f} × {bonus_target_pct:.2f}% × 93.9% × {individual_modifier_pct:.0f}%
                    = ${bonus:,.2f}
            """,
            language="text",
        )