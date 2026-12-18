import csv
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from bankapp.models import Transaction

REQUIRED_COLUMNS = {"Dato", "Beløb", "Tekst"}


def read_transactions(path: Path) -> list[Transaction]:
    with open(path, encoding="cp1252", newline="") as file:
        return parse_transactions(file)


def parse_transactions(lines: Iterable[str]) -> list[Transaction]:
    reader = csv.DictReader(lines, delimiter=";", restval="")

    missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"Filen mangler kolonnerne: {', '.join(sorted(missing))}")

    transactions = []
    for row in reader:
        transaction = Transaction(
            date=datetime.strptime(row["Dato"], "%d-%m-%Y").date(),
            amount=row["Beløb"].replace(".", "").replace(",", "."),
            text=row["Tekst"],
        )
        transactions.append(transaction)

    if not transactions:
        raise ValueError("Filen indeholder ingen transaktioner")
    return transactions
