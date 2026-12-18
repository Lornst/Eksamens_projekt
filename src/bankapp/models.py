"""Datamodellen for en transaktion, valideret med Pydantic."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class Transaction(BaseModel):
    """En postering fra banken: dato, beløb og tekst."""

    date: date
    amount: Decimal
    text: str


class StoredTransaction(Transaction):
    """En transaktion, som er gemt i databasen og derfor har et id."""

    id: int


def format_kr(amount: Decimal | float) -> str:
    """Viser et beløb på dansk, fx -1234.5 -> '-1.234,50 kr.'"""
    english = f"{amount:,.2f}"  # '-1,234.50'
    danish = english.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{danish} kr."
