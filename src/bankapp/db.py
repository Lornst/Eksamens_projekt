"""Gemmer og henter transaktioner i en SQLite-database."""

import sqlite3

from bankapp.models import StoredTransaction, Transaction

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS transactions (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    date   TEXT NOT NULL,
    amount TEXT NOT NULL,
    text   TEXT NOT NULL
)
"""


def connect(db_path: str) -> sqlite3.Connection:
    """Åbn databasen og sørg for, at tabellen findes."""
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row  # Så rækker kan læses som row["date"]
    connection.execute(CREATE_TABLE)
    return connection


def replace_transactions(
    connection: sqlite3.Connection, transactions: list[Transaction]
) -> int:
    """Slet alle gamle transaktioner og gem de nye. Returnerer antal gemte."""
    connection.execute("DROP TABLE IF EXISTS transactions")
    connection.execute(CREATE_TABLE)
    for transaction in transactions:
        connection.execute(
            "INSERT INTO transactions (date, amount, text) VALUES (?, ?, ?)",
            (transaction.date.isoformat(), str(transaction.amount), transaction.text),
        )
    connection.commit()
    return len(transactions)


def get_transactions(connection: sqlite3.Connection) -> list[StoredTransaction]:
    """Hent alle transaktioner, nyeste først."""
    rows = connection.execute(
        "SELECT id, date, amount, text FROM transactions ORDER BY date DESC, id DESC"
    ).fetchall()

    transactions = []
    for row in rows:
        transactions.append(StoredTransaction(**dict(row)))
    return transactions


def get_months(connection: sqlite3.Connection) -> list[str]:
    """Alle måneder, der findes i data, fx ["2026-12", "2026-11"]."""
    rows = connection.execute(
        "SELECT DISTINCT substr(date, 1, 7) AS month FROM transactions "
        "ORDER BY month DESC"
    ).fetchall()

    months = []
    for row in rows:
        months.append(row["month"])
    return months


def get_spending(connection: sqlite3.Connection, start: str, end: str) -> list[dict]:
    """Forbrug pr. tekst fra start- til slutmåned (begge med). Kun udgifter."""
    rows = connection.execute(
        "SELECT text, ROUND(-SUM(CAST(amount AS REAL)), 2) AS spent, "
        "COUNT(*) AS count FROM transactions "
        "WHERE substr(date, 1, 7) BETWEEN ? AND ? AND CAST(amount AS REAL) < 0 "
        "GROUP BY text ORDER BY spent DESC",
        (start, end),
    ).fetchall()

    spending = []
    for row in rows:
        spending.append(dict(row))  # fx {"text": "Netto", "spent": 312.4, "count": 2}
    return spending
