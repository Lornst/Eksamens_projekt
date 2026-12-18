"""Læser bankens CSV-eksport og laver hver række om til en Transaction."""

import csv
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from bankapp.models import Transaction

REQUIRED_COLUMNS = {"Dato", "Beløb", "Tekst"}


def read_transactions(path: Path) -> list[Transaction]:
    """Læs en CSV-fil fra disken (bruges af CLI'en)."""
    with open(path, encoding="cp1252", newline="") as file:
        return parse_transactions(file)


def parse_transactions(lines: Iterable[str]) -> list[Transaction]:
    """Lav CSV-linjer fra banken (semikolon-separeret) om til transaktioner.

    Giver ValueError, hvis linjerne ikke har det rigtige format.
    """
    # restval="" betyder: mangler et felt i en række, bliver det en tom tekst
    reader = csv.DictReader(lines, delimiter=";", restval="")

    missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"Filen mangler kolonnerne: {', '.join(sorted(missing))}")

    transactions = []
    for row in reader:
        transaction = Transaction(
            # "21-09-2026" -> date(2026, 9, 21)
            date=datetime.strptime(row["Dato"], "%d-%m-%Y").date(),
            # "-1.234,56" -> "-1234.56", som Pydantic laver om til en Decimal
            amount=row["Beløb"].replace(".", "").replace(",", "."),
            text=row["Tekst"],
        )
        transactions.append(transaction)

    # En tom fil må ikke slette de data, der allerede er importeret
    if not transactions:
        raise ValueError("Filen indeholder ingen transaktioner")
    return transactions
