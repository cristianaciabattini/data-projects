# Learning log – Books to Scrape

Diario personale del progetto: cosa ho imparato, decisioni prese e perché, domande, problemi.
Serve come base per la sezione "Learning" del README.

Come lavoro: le idee e le scelte sono mie; il codice lo scrive Claude, che me lo spiega. Io decido, provo e approvo ogni commit.

## 2026-12-12 – Piano e preparazione

### Cosa ho imparato
- **books.toscrape.com** è un sito finto, fatto apposta per esercitarsi con lo scraping: 1000 libri in 50 categorie, con prezzi e voti inventati.
- **Perché non si può fare nel browser come il progetto 3**: una pagina web può leggere un altro sito solo se quel sito lo permette con l'intestazione `Access-Control-Allow-Origin` (CORS). TVmaze la manda (`*` = tutti), books.toscrape.com no. Quindi lo scraping deve girare come programma sul computer.
- **Ambiente virtuale** (`.venv`): una cartella con Python e le librerie solo per questo progetto, così non tocco il resto del Mac. Non va nel repository: si ricrea con un comando.
- **`requirements.txt`**: l'elenco delle librerie con le versioni esatte, per installarle tutte con `pip install -r requirements.txt`.

### Decisioni e perché
- **Python**: già installato, ha SQLite incluso, è il linguaggio più usato per lo scraping. (Node.js non è installato.)
- **requests + BeautifulSoup**: `requests` scarica la pagina, `BeautifulSoup` trova i dati nell'HTML. Sono le librerie standard e il codice si legge bene.
- **SQLite**: un vero database in un solo file, senza server e senza password (quindi nessun segreto da proteggere). CSV o JSON non sarebbero un database.
- **Streamlit** per l'interfaccia: una pagina web con tabella, filtri e grafici in poche righe di Python.
- **1000 libri passando dalle 50 categorie**: le pagine delle categorie hanno già titolo, prezzo, voto, disponibilità e copertina, e in più dicono la categoria. Circa 70 pagine invece di più di 1000.
- **Il database non va nel repository** (`*.db` nel `.gitignore`): è un file generato; nel README spiego come ricrearlo.
- **Scraping educato**: una piccola pausa tra una pagina e l'altra, anche se il sito è fatto per esercitarsi.
