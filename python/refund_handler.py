"""Financial sign convention helpers: raw amount magnitudes are positive."""
def net_expense(gross_expenses: float, refunds: float) -> float:
    return round(float(gross_expenses) - float(refunds), 2)
