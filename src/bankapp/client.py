"""HTTP-klient, som CLI'en og Streamlit bruger til at tale med API'et.

Funktionerne kan give httpx.RequestError (API'et svarer ikke)
og httpx.HTTPStatusError (API'et svarer med en fejlkode).
"""

import httpx

from bankapp.config import API_URL
from bankapp.models import StoredTransaction, Transaction

TIMEOUT_SECONDS = 10


def get_transactions() -> list[StoredTransaction]:
    response = httpx.get(f"{API_URL}/transactions", timeout=TIMEOUT_SECONDS)
    response.raise_for_status()

    transactions = []
    for item in response.json():
        transactions.append(StoredTransaction(**item))
    return transactions


def replace_transactions(transactions: list[Transaction]) -> dict:
    """Send en hel CSV-fils transaktioner. API'et sletter de gamle først."""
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
