from decimal import Decimal
from ipp_agent.calc import compute_total_fy25_wages, compute_bonus

def test_wage_math():
    sep_dec, total = compute_total_fy25_wages(
        Decimal("50000"),  # Aug 2024 YTD
        Decimal("80000"),  # Dec 2024 YTD
        Decimal("60000"),  # Aug 2025 YTD
    )
    assert sep_dec == Decimal("30000")
    assert total == Decimal("90000")

def test_bonus_calc():
    # total 90,000; target 10%; company 93.9%; individual 140%
    total = Decimal("90000")
    bonus = compute_bonus(total, Decimal("10"), Decimal("140"))
    expected = Decimal("90000") * Decimal("0.10") * Decimal("0.939") * Decimal("1.40")
    assert bonus.quantize(Decimal("0.01")) == expected.quantize(Decimal("0.01"))