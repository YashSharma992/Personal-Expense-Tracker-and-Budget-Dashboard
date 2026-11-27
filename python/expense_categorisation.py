"""Transparent keyword categorisation baseline."""
RULES = {
    "Food": ("restaurant", "meal", "biryani", "cafe", "food"),
    "Groceries": ("grocery", "supermart", "daily mart", "basket", "grocer"),
    "Transportation": ("metro", "commute", "ride", "fuel", "transport"),
    "Shopping": ("clothing", "shopping", "electro", "style hub"),
    "Education": ("course", "education", "books", "stationery", "tuition"),
    "Healthcare": ("pharmacy", "clinic", "health", "medical"),
    "Entertainment": ("movie", "cinema", "stream", "game", "entertainment"),
    "Utilities": ("electricity", "utility", "water bill", "internet", "broadband"),
    "Rent": ("rent", "apartment"),
    "Travel": ("travel", "trip", "hotel", "rail", "booking"),
}

def categorise(description: str, merchant: str = "") -> str:
    text = f"{description or ''} {merchant or ''}".casefold()
    for category, terms in RULES.items():
        if any(term in text for term in terms): return category
    return "Uncategorised"
