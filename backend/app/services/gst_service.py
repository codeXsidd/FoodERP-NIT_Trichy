"""Decimal-based GST calculation and number-to-words utility."""

from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Tuple


def calculate_gst(
    taxable_amount: float,
    gst_rate: float,
    is_interstate: bool = False,
) -> Dict[str, float]:
    """Calculate exact CGST, SGST, IGST, and Grand Total using Decimal precision."""
    dec_taxable = Decimal(str(taxable_amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    dec_rate = Decimal(str(gst_rate))

    total_gst = (dec_taxable * dec_rate / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    if is_interstate:
        igst = total_gst
        cgst = Decimal("0.00")
        sgst = Decimal("0.00")
    else:
        half_gst = (total_gst / Decimal("2")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        cgst = half_gst
        sgst = total_gst - cgst  # Prevent rounding loss
        igst = Decimal("0.00")

    grand_total = (dec_taxable + total_gst).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "taxable_amount": float(dec_taxable),
        "gst_rate": float(dec_rate),
        "cgst_amount": float(cgst),
        "sgst_amount": float(sgst),
        "igst_amount": float(igst),
        "total_tax": float(total_gst),
        "total_amount": float(grand_total),
    }


def number_to_indian_rupees(amount: float) -> str:
    """Convert a financial amount into Indian Rupees in words."""
    try:
        rupees = int(amount)
        paise = int(round((amount - rupees) * 100))

        units = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine",
                 "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen",
                 "Seventeen", "Eighteen", "Nineteen"]
        tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]

        def convert_chunk(n: int) -> str:
            if n == 0:
                return ""
            elif n < 20:
                return units[n]
            elif n < 100:
                return tens[n // 10] + (" " + units[n % 10] if n % 10 != 0 else "")
            else:
                return units[n // 100] + " Hundred" + (" and " + convert_chunk(n % 100) if n % 100 != 0 else "")

        if rupees == 0:
            words = "Zero Rupees"
        else:
            crores = rupees // 10000000
            rupees %= 10000000
            lakhs = rupees // 100000
            rupees %= 100000
            thousands = rupees // 1000
            rupees %= 1000
            rem = rupees

            parts = []
            if crores > 0:
                parts.append(convert_chunk(crores) + " Crore")
            if lakhs > 0:
                parts.append(convert_chunk(lakhs) + " Lakh")
            if thousands > 0:
                parts.append(convert_chunk(thousands) + " Thousand")
            if rem > 0:
                parts.append(convert_chunk(rem))

            words = " ".join(parts) + " Rupees"

        if paise > 0:
            words += " and " + convert_chunk(paise) + " Paise"

        return words + " Only"
    except Exception:
        return f"Rupees {amount:.2f} Only"
