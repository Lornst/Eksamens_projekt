"""Streamlit-siden. Start med: uv run streamlit run src/bankapp/dashboard.py"""

import httpx
import plotly.express as px
import streamlit as st

from bankapp.client import (
    get_months,
    get_spending,
    get_transactions,
    replace_transactions,
)
from bankapp.config import API_URL
from bankapp.csv_reader import parse_transactions
from bankapp.models import format_kr

st.set_page_config(page_title="Mine transaktioner", layout="wide")
st.title("Mine transaktioner")

# Import af CSV i sidebaren. En ny fil erstatter al tidligere data.
# Ligger før data hentes, så de nye rækker vises med det samme.
st.sidebar.header("Importér CSV")
st.sidebar.caption("En ny fil erstatter de data, der er importeret før.")
uploaded = st.sidebar.file_uploader("Vælg en CSV-fil fra banken", type="csv")
if uploaded is not None and st.sidebar.button("Importér"):
    try:
        lines = uploaded.getvalue().decode("cp1252").splitlines()
        result = replace_transactions(parse_transactions(lines))
        st.sidebar.success(f"{result['imported']} transaktioner importeret.")
    except ValueError as error:
        st.sidebar.error(f"Kunne ikke læse filen: {error}")
    except httpx.HTTPError:
        st.sidebar.error(f"Kan ikke importere: API'et på {API_URL} svarer ikke.")

try:
    transactions = get_transactions()
    months = get_months()
except httpx.HTTPStatusError as error:
    st.error(f"API'et svarede med fejl {error.response.status_code}")
    st.stop()
except httpx.RequestError:
    st.error(f"Kan ikke kontakte API'et på {API_URL}. Start det med: uv run bank-api")
    st.stop()

if not transactions:
    st.info("Ingen transaktioner endnu. Importér en CSV-fil i menuen til venstre.")
    st.stop()

money_in = 0
money_out = 0
for transaction in transactions:
    if transaction.amount > 0:
        money_in += transaction.amount
    else:
        money_out += transaction.amount

col_in, col_out, col_net = st.columns(3)
col_in.metric("Ind", format_kr(money_in))
col_out.metric("Ud", format_kr(money_out))
col_net.metric("Netto", format_kr(money_in + money_out))

st.subheader(f"Alle transaktioner ({len(transactions)})")
rows = []
for transaction in transactions:
    rows.append(
        {
            "Dato": transaction.date.strftime("%d-%m-%Y"),
            "Beløb": format_kr(transaction.amount),
            "Tekst": transaction.text,
        }
    )
st.dataframe(rows, hide_index=True, width="stretch")

st.subheader("Forbrug pr. periode")
col_start, col_end, col_top = st.columns(3)
start = col_start.selectbox("Fra måned", months)  # kun måneder, der findes i data
end = col_end.selectbox("Til måned", months)

if start > end:  # "2026-11" > "2026-10", så tekst kan sammenlignes direkte
    st.warning("Fra-måneden skal være før eller lig med til-måneden.")
    st.stop()

spending = get_spending(start, end)

if not spending:
    st.info("Ingen udgifter i den valgte periode.")
else:
    choices = list(range(1, len(spending) + 1))  # 1, 2, ..., antal tekster
    top = col_top.selectbox(
        "Antal i diagrammet", choices, index=min(8, len(spending)) - 1
    )

    table = []
    for row in spending:
        table.append(
            {
                "Tekst": row["text"],
                "Antal": row["count"],
                "Brugt": format_kr(row["spent"]),
            }
        )

    names = []
    values = []
    for row in spending[:top]:  # kun de største, så mange som valgt
        names.append(row["text"])
        values.append(row["spent"])

    col_table, col_chart = st.columns(2)
    col_table.dataframe(table, hide_index=True)
    col_chart.plotly_chart(px.pie(names=names, values=values))
