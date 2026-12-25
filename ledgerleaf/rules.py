"""Editable keyword rules used to categorize transaction descriptions."""

CATEGORY_RULES = {
    "Groceries": ("grocery", "market", "aldi", "trader joe", "whole foods", "kroger"),
    "Dining": ("restaurant", "cafe", "coffee", "pizza", "taco", "doordash", "ubereats"),
    "Transportation": ("gas", "fuel", "shell", "chevron", "uber", "lyft", "transit"),
    "Housing & Utilities": ("rent", "electric", "water bill", "internet", "utility"),
    "Shopping": ("amazon", "target", "walmart", "store", "clothing"),
    "Entertainment": ("movie", "cinema", "spotify", "netflix", "concert", "steam"),
    "Health": ("pharmacy", "doctor", "medical", "dentist", "clinic"),
    "Income": ("payroll", "paycheck", "salary", "direct deposit"),
}

def categorize(description: str, amount: float) -> str:
    """Return the first matching category, otherwise a safe fallback."""
    normalized = description.casefold()
    for category, keywords in CATEGORY_RULES.items():
        if any(keyword in normalized for keyword in keywords):
            return category
    return "Other income" if amount > 0 else "Uncategorized"
