from flask import Flask, request
from pydantic import ValidationError

from bankapp.models import Transaction

app = Flask(__name__)

transactions: list[Transaction] = []


def get_date(transaction: Transaction):
    return transaction.date


def get_spent(row: dict):
    return row["spent"]


@app.get("/transactions")
def list_transactions():
    result = []
    for transaction in sorted(transactions, key=get_date, reverse=True):
        result.append(transaction.model_dump(mode="json"))
    return result


@app.put("/transactions")
def replace_transactions():
    data = request.get_json(silent=True)
    if not isinstance(data, list):
        return {"error": "Body skal være en JSON-liste"}, 400

    new_transactions = []
    try:
        for item in data:
            new_transactions.append(Transaction(**item))
    except ValidationError as error:
        return {"error": str(error)}, 400

    transactions.clear()
    transactions.extend(new_transactions)
    return {"imported": len(transactions)}


@app.get("/months")
def list_months():
    months = []
    for transaction in transactions:
        month = transaction.date.strftime("%Y-%m")
        if month not in months:
            months.append(month)
    months.sort(reverse=True)
    return months


@app.get("/spending")
def spending_per_text():
    start = request.args.get("start")
    end = request.args.get("end")
    if start is None or end is None:
        return {"error": "Angiv start og end, fx ?start=2026-10&end=2026-12"}, 400

    totals = {}
    counts = {}
    for transaction in transactions:
        month = transaction.date.strftime("%Y-%m")
        if start <= month <= end and transaction.amount < 0:
            text = transaction.text
            totals[text] = totals.get(text, 0) - transaction.amount
            counts[text] = counts.get(text, 0) + 1

    spending = []
    for text, total in totals.items():
        spending.append({"text": text, "spent": float(total), "count": counts[text]})
    spending.sort(key=get_spent, reverse=True)
    return spending


def main() -> None:
    app.run(port=5000)
