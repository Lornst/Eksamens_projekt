"""Indstillinger, der læses fra miljøvariabler (eller en .env-fil)."""

import os

from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:5000")
DB_PATH = os.getenv("DB_PATH", "bankapp.db")
