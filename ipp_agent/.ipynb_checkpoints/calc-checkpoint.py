from __future__ import annotations
from decimal import Decimal
from typing import Tuple

from .config import COMPANY_MODIFIER

def compute_total_fy25_wages(
    ytd_gross_aug_2024: Decimal,
    ytd_gross_dec_2024: Decimal,
    ytd_gross_aug_2025: Decimal,
) -> Tuple[Decimal, Decimal]:
    """Return (sep_dec_2024, total_fy25) as Decimal values.

    Sep–Dec 2024 = Dec 2024 YTD - Aug 2024 YTD
    Total FY25   = (Sep–Dec 2024) + Aug 2025 YTD
    """
    sep_dec_2024 = ytd_gross_dec_2024 - ytd_gross_aug_2024
    total_fy25 = sep_dec_2024 + ytd_gross_aug_2025
    return sep_dec_2024, total_fy25


def compute_bonus(
    total_fy25: Decimal,
    bonus_target_pct: Decimal,
    individual_modifier_pct: Decimal,
) -> Decimal:
    """Bonus = FY25 × (bonus_target/100) × COMPANY_MODIFIER × (individual/100)."""
    return (
        total_fy25
        * (bonus_target_pct / Decimal(100))
        * COMPANY_MODIFIER
        * (individual_modifier_pct / Decimal(100))
    )