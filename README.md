# bankapp

En app der giver overblik over dine banktransaktioner. Du eksporterer en CSV-fil fra din netbank og importerer den i appen. Så kan du se alle transaktioner, hvor meget du har fået ind og brugt, og et cirkeldiagram over hvor pengene er gået hen i en periode, du selv vælger.

## Hvorfor

Bankens egen app viser posteringerne en ad gangen, men det er svært at se, hvor mange penge man egentlig bruger hos de forskellige steder over flere måneder. Bankapps samler ofte i faste kategorier, som ikke altid passer til ens eget forbrug.

Denne app viser forbruget direkte efter teksten fra banken, så du kan se præcis hvilke butikker og betalinger der fylder mest. Du vælger selv fra og til måned, og hvor mange der skal vises i diagrammet. Alt kører lokalt på din egen computer, så dine bankdata ikke sendes nogen steder hen.

## Kør appen

Start API'et og Streamlit i hver sin terminal:

```bash
uv run bank-api
uv run streamlit run src/bankapp/dashboard.py
```

Importer en CSV-fil i menuen til venstre, fx `data/mock_transaktioner.csv` med opdigtede data. En ny fil erstatter de gamle data.

Fra terminalen:

```bash
uv run bank import data/mock_transaktioner.csv
uv run bank list --limit 10
```

Indstillinger kan ændres i `.env`, se `.env.example`.

## CSV formatet

Filen skal have samme format som bankens eksport. Kolonnerne er adskilt med semikolon, tegnsættet er Windows 1252, datoer skrives som dag, måned, år og beløb skrives med komma.

```
"Dato";"Beløb";"Tekst";
02-11-2026;-89,95;"Dankort-køb: Føtex Nørrebro";
```

Rigtige bankudtræk må ikke ligge i git. Derfor udelukker `.gitignore` alle CSV-filer undtagen mock filen.

## Hvordan appen er bygget op

CSV-filen bliver læst og lavet om til Transaction objekter, som Pydantic tjekker. Derefter sendes de over HTTP til et Flask API, som holder dem i en liste i hukommelsen. Både kommandolinjen og Streamlit siden henter data fra API'et.

Filerne i `src/bankapp`:

`models.py` indeholder Pydantic modellen Transaction og funktionen format_kr, som viser beløb på dansk.

`csv_reader.py` læser CSV-filen, omregner dansk dato og beløb og laver Transaction objekter.

`api.py` er Flask API'et. Det holder transaktionerne i en liste og regner måneder og forbrug ud.

`client.py` laver HTTP kald til API'et med httpx.

`cli.py` er kommandolinjen med `bank import` og `bank list`.

`dashboard.py` er Streamlit siden.

`config.py` læser API_URL fra `.env`.

## API

`GET /transactions` giver alle transaktioner, nyeste først.

`PUT /transactions` erstatter alle transaktioner med dem, der sendes med som en JSON liste. Svarer med 400, hvis data er ugyldige.

`GET /months` giver de måneder, der findes i data.

`GET /spending?start=2026-10&end=2026-12` giver forbruget pr. tekst i perioden, største først.

## Valg jeg har truffet

Data gemmes kun i hukommelsen og ikke i en database. Formålet er at analysere en fil, ikke at gemme den, og så ligger der ingen bankdata tilbage på computeren. Når API'et genstartes, skal filen importeres igen.

Jeg bruger argparse, fordi det ligger i standardbiblioteket.

Import bruger PUT og ikke POST, fordi en import erstatter alle transaktioner, og det er det PUT betyder i HTTP.

Beløb er Decimal i Python, så der ikke kommer afrundingsfejl, når de lægges sammen.

Der er ikke noget login, fordi appen er lavet til at køre lokalt på din egen computer.

## Udvikling

```bash
uv run ruff check .
uv run ruff format .
```
