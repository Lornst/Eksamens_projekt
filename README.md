# bankapp

En lille app, der giver overblik over dine banktransaktioner. Du eksporterer en
CSV-fil fra din netbank, importerer den med en kommando, og kan så se alle
transaktioner i terminalen eller i en Streamlit-side med total ind, ud og netto.

Det er version 1: import og visning af alle transaktioner. API'et er bygget, så
der nemt kan komme flere funktioner til (filtre, månedsoversigt, grafer).

## Sådan kører du det

Kræver [uv](https://docs.astral.sh/uv/).

```bash
uv sync                      # installér afhængigheder
cp .env.example .env         # valgfrit: ret API_URL eller DB_PATH

uv run bank-api              # terminal 1: start API'et på http://127.0.0.1:5000

uv run bank import data/mock_transaktioner.csv   # terminal 2: importér
uv run bank list                                 # vis de 50 nyeste
uv run bank list --limit 10

uv run streamlit run src/bankapp/dashboard.py    # åbn Streamlit-siden
```

Importerer du den samme fil igen, springes transaktioner over, som allerede
findes.

## CSV-formatet

Filen skal se ud som bankens eksport: semikolon som skilletegn, Windows-1252
tegnsæt, dansk dato og decimalkomma.

```
"Dato";"Beløb";"Tekst";
02-11-2026;-89,95;"Dankort-køb: Føtex Nørrebro";
```

`data/mock_transaktioner.csv` er opdigtede data i samme format. Rigtige
bankudtræk må ikke i git, og `.gitignore` udelukker alle andre CSV-filer.

## Opbygning

```
CSV ─► csv_reader (Pydantic) ─► CLI ─HTTP─► Flask API ─► SQLite
                                               ▲
                              Streamlit ─HTTP──┘
```

| Fil | Ansvar |
| --- | --- |
| `src/bankapp/models.py` | `Transaction` (Pydantic) omdanner dansk dato og beløb |
| `src/bankapp/csv_reader.py` | Læser CSV-filen til en liste af `Transaction` |
| `src/bankapp/db.py` | Opretter tabellen, gemmer og henter fra SQLite |
| `src/bankapp/api.py` | Flask: `GET /transactions` og `POST /transactions` |
| `src/bankapp/client.py` | httpx-kald til API'et med forståelige fejlbeskeder |
| `src/bankapp/cli.py` | `bank import` og `bank list` (argparse) |
| `src/bankapp/dashboard.py` | Streamlit-siden |
| `src/bankapp/config.py` | Læser `API_URL` og `DB_PATH` fra `.env` |

### API

| Metode | Sti | Beskrivelse |
| --- | --- | --- |
| GET | `/transactions` | Alle transaktioner, nyeste først |
| POST | `/transactions` | Body: JSON-liste af `{date, amount, text}`. Svar `201` med `{inserted, skipped}`, eller `400` ved ugyldige data |

Beløb sendes som tekst (`"-89.95"`) og gemmes som tekst i databasen, så der
ikke opstår afrundingsfejl. I Python er de `Decimal`.

## Valg og kendte begrænsninger

- **sqlite3 uden ORM**: én tabel, så ren SQL er nemmest at læse og forklare.
- **argparse**: ligger i standardbiblioteket, så CLI'en kræver ingen ekstra pakke.
- **Dubletter** genkendes på dato + beløb + tekst. To helt ens køb samme dag
  bliver derfor kun gemt én gang.
- Der er ingen login. API'et er tænkt til at køre lokalt på din egen maskine.

## Udvikling

```bash
uv run pytest                 # tests
uv run ruff check .           # lint
uv run ruff format .          # formatering
```
