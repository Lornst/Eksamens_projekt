from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class Transaction(BaseModel):
    date: date
    amount: Decimal
    text: str


def format_kr(amount: Decimal | float) -> str:
    english = f"{amount:,.2f}"
    danish = english.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{danish} kr."
