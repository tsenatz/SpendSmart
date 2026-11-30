from dataclasses import dataclass
from datetime import date


@dataclass
class Expense:
    """One transaction. Shared by every component - do not change field names."""
    id: int
    amount: float
    category: str
    date: date
    description: str = ""
