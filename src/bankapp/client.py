import httpx

from bankapp.config import API_URL
from bankapp.models import Transaction

TIMEOUT_SECONDS = 10


def get_transactions() -> list[Transaction]:
    response = httpx.get(f"{API_URL}/transactions", timeout=TIMEOUT_SECONDS)
    response.raise_for_status()

    transactions = []
    for item in response.json():
        transactions.append(Transaction(**item))
    return transactions


def replace_transactions(transactions: list[Transaction]) -> dict:
    body = []
    for transaction in transactions:
        body.append(transaction.model_dump(mode="json"))
    response = httpx.put(f"{API_URL}/transactions", json=body, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.json()


def get_months() -> list[str]:
    response = httpx.get(f"{API_URL}/months", timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.json()


def get_spending(start: str, end: str) -> list[dict]:
    response = httpx.get(
        f"{API_URL}/spending",
        params={"start": start, "end": end},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()
