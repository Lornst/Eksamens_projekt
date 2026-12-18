"""Kommandolinjen: `bank import <fil>` og `bank list`."""

import argparse
import sys
from pathlib import Path

import httpx

from bankapp.client import get_transactions, replace_transactions
from bankapp.config import API_URL
from bankapp.csv_reader import read_transactions
from bankapp.models import format_kr


def import_file(file: str | None) -> None:
    if file is None:
        print("Angiv en fil, fx: bank import data/mock_transaktioner.csv")
        sys.exit(1)

    path = Path(file)
    if not path.is_file():
        print(f"Filen findes ikke: {path}")
        sys.exit(1)

    try:
        transactions = read_transactions(path)
    except ValueError as error:
        print(f"Kunne ikke læse {path}: {error}")
        sys.exit(1)

    result = replace_transactions(transactions)
    print(
        f"{result['imported']} transaktioner importeret. Tidligere data er erstattet."
    )


def list_transactions(limit: int) -> None:
    transactions = get_transactions()
    if not transactions:
        print("Ingen transaktioner endnu. Importér en fil med: bank import <fil>")
        return

    for t in transactions[:limit]:
        print(f"{t.date:%d-%m-%Y}  {format_kr(t.amount):>16}  {t.text}")
    print(f"\nViser {min(limit, len(transactions))} af {len(transactions)}.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="bank", description="Oversigt over dine banktransaktioner."
    )
    parser.add_argument(
        "command",
        choices=["import", "list"],
        help="import: indlæs en CSV-fil fra banken. list: vis transaktioner",
    )
    parser.add_argument("file", nargs="?", help="CSV-filen (kun ved import)")
    parser.add_argument(
        "--limit", type=int, default=50, help="Hvor mange der vises (standard 50)"
    )
    args = parser.parse_args()

    try:
        if args.command == "import":
            import_file(args.file)
        else:
            list_transactions(args.limit)
    except httpx.HTTPStatusError as error:
        print(f"API'et svarede med fejl {error.response.status_code}")
        print(error.response.text)
        sys.exit(1)
    except httpx.RequestError:
        print(f"Kan ikke kontakte API'et på {API_URL}. Kører det?")
        print("Start det med: uv run bank-api")
        sys.exit(1)
