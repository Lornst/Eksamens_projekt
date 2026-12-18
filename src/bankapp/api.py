"""Flask-API'et: giver adgang til transaktionerne over HTTP."""

from flask import Flask, request
from pydantic import ValidationError

from bankapp import db
from bankapp.config import DB_PATH
from bankapp.models import Transaction

app = Flask(__name__)


@app.get("/transactions")
def list_transactions():
    connection = db.connect(DB_PATH)
    transactions = db.get_transactions(connection)
    connection.close()

    result = []
    for transaction in transactions:
        result.append(transaction.model_dump(mode="json"))  # dato og Decimal -> tekst
    return result


@app.put("/transactions")
def replace_transactions():
    """Erstatter ALLE transaktioner med dem i body (én CSV-fil ad gangen)."""
    data = request.get_json(silent=True)  # None hvis body ikke er JSON
    if not isinstance(data, list):
        return {"error": "Body skal være en JSON-liste"}, 400

    transactions = []
    try:
        for item in data:
            transactions.append(Transaction(**item))
    except ValidationError as error:
        return {"error": str(error)}, 400

    connection = db.connect(DB_PATH)
    imported = db.replace_transactions(connection, transactions)
    connection.close()
    return {"imported": imported}


@app.get("/months")
def list_months():
    connection = db.connect(DB_PATH)
    months = db.get_months(connection)
    connection.close()
    return months


@app.get("/spending")
def spending_per_text():
    start = request.args.get("start")  # fx /spending?start=2026-10&end=2026-12
    end = request.args.get("end")
    if start is None or end is None:
        return {"error": "Angiv start og end, fx ?start=2026-10&end=2026-12"}, 400

    connection = db.connect(DB_PATH)
    spending = db.get_spending(connection, start, end)
    connection.close()
    return spending


def main() -> None:
    app.run(port=5000)
