def fmt_currency(amount, currency="USD"):
    symbols = {"USD": "$", "EUR": "€", "GBP": "£", "CNY": "¥", "JPY": "¥"}
    sym = symbols.get(currency, currency + " ")
    return f"{sym}{amount:,.2f}"


def fmt_weight(kg):
    if kg >= 1000:
        return f"{kg / 1000:,.1f} t"
    return f"{kg:,.1f} kg"


def fmt_distance(km):
    if km >= 1000:
        return f"{km:,.0f} km"
    return f"{km:.1f} km"


def fmt_co2(kg):
    if kg >= 1000:
        return f"{kg / 1000:,.2f} t CO2"
    return f"{kg:,.1f} kg CO2"


def fmt_days(days):
    if days < 1:
        hours = int(days * 24)
        return f"{hours}h"
    d = int(days)
    if d == 1:
        return "1 day"
    return f"{d} days"


def fmt_table(headers, rows, col_widths=None):
    """Bare-bones text table. Use rich for anything fancier."""
    if col_widths is None:
        col_widths = []
        for i, h in enumerate(headers):
            max_w = len(str(h))
            for row in rows:
                if i < len(row):
                    max_w = max(max_w, len(str(row[i])))
            col_widths.append(max_w + 2)

    def _fmt_row(cells):
        parts = []
        for i, cell in enumerate(cells):
            w = col_widths[i] if i < len(col_widths) else 15
            parts.append(str(cell).ljust(w))
        return "  ".join(parts)

    lines = [_fmt_row(headers)]
    lines.append("  ".join("-" * w for w in col_widths))
    for row in rows:
        lines.append(_fmt_row(row))
    return "\n".join(lines)
