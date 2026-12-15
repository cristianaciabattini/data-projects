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

## 2026-12-12 – Scraper: una pagina

### Cosa ho imparato
- Per fare scraping prima si **guarda l'HTML** della pagina e si cerca dove stanno i dati: ogni libro è in un blocco `<article class="product_pod">`.
- BeautifulSoup cerca nell'HTML: `find` trova il primo elemento, `find_all` li trova tutti, `get_text()` prende il testo.
- Il voto non è scritto come numero ma nella **classe** dell'elemento (`star-rating Two`): un dizionario lo traduce in numero (`"Two"` → 2).
- I dati vanno **puliti** prima di salvarli: `"£45.17"` diventa il numero `45.17`, così poi si può ordinare e filtrare.
- I link nella pagina sono relativi (`../../../libro/index.html`): `urljoin` li trasforma in indirizzi completi.
- `timeout=10` evita che il programma resti bloccato se il sito non risponde; `raise_for_status()` ferma il programma con un errore chiaro se la pagina non esiste.
- `if __name__ == "__main__":` contiene codice che parte solo quando lancio il file direttamente (`python scraper.py`), non quando un altro file lo usa.

### Problemi incontrati
- Il sito dice esplicitamente che prezzi e voti sono inventati ("randomly assigned"): i dati servono per esercitarsi, non hanno significato reale.

## 2026-12-12 – Scraper: tutti i 1000 libri

### Cosa ho imparato
- Le 50 categorie sono nel menu laterale della homepage: una lista dentro una lista. `select("div.side_categories ul li ul li a")` usa un **selettore CSS** (come nel CSS del progetto 3) per prendere solo i link interni.
- **Paginazione**: le categorie con più di 20 libri hanno più pagine. Il programma segue il pulsante "next" con un ciclo `while`, finché il pulsante non c'è più (ultima pagina).
- `time.sleep(0.5)`: mezzo secondo di pausa prima di ogni pagina, per non sovraccaricare il sito.
- Un **set** (`{...}`) tiene solo valori diversi: contando i link diversi, Claude ha verificato che non ci sono libri doppi.

### Risultato della prova
- 1000 libri raccolti, 1000 diversi, in circa 1 minuto e mezzo (81 pagine: 1 homepage + 80 pagine di categoria).

## 2026-12-12 – Database SQLite

### Cosa ho imparato
- **SQLite** salva tutto in un unico file (`books.db`), creato automaticamente al primo collegamento. Non servono server né password.
- Una **tabella** è come un foglio di calcolo: una riga per libro, una colonna per ogni dato. Ogni colonna ha un tipo (`TEXT`, `INTEGER`, `REAL` = numero con la virgola).
- `UNIQUE` su `book_url`: due righe non possono avere lo stesso link. Con `ON CONFLICT ... DO UPDATE` ("upsert") se rilancio lo scraper il libro viene aggiornato invece di essere duplicato.
- **Segnaposto `?`**: i valori non vengono mai incollati nel testo del comando SQL, ma passati a parte. È la protezione contro la **SQL injection** (come `esc()` nel progetto 3 per l'HTML). Un titolo con l'apostrofo (*It's Only the Himalayas*) viene salvato senza problemi.
- `scraped_at` registra quando è stato raccolto ogni libro.
- Con il comando `sqlite3 books.db` posso interrogare il database direttamente, per esempio contare i libri per categoria.

### Decisioni e perché
- **Una sola tabella** invece di due (libri + categorie): più semplice da capire e da usare nell'interfaccia; con 1000 righe ripetere il nome della categoria non è un problema.
- **Due file separati**: `scraper.py` raccoglie, `database.py` salva e legge. L'interfaccia userà `database.py`.

### Problemi incontrati
- Al secondo giro di prova il sito non ha risposto in tempo (`Read timed out`) e il programma si è fermato. Il database non è stato rovinato, perché i libri vengono salvati solo alla fine, quando sono stati raccolti tutti. Succede con i siti esterni: serve un modo per riprovare.
- Il sito ha una categoria chiamata "Default" con 152 libri: è un nome del sito stesso, non un errore dello scraper.

## 2026-12-12 – Riprovare se il sito non risponde

### Cosa ho imparato
- `try` / `except`: "prova a fare questo; se succede questo errore, fai quest'altro" invece di fermare il programma.
- `get_page` ora prova fino a 3 volte, aspettando 5 e poi 10 secondi tra un tentativo e l'altro. Se anche il terzo fallisce, si ferma con l'errore (`raise`): meglio fermarsi con un messaggio chiaro che salvare dati incompleti.
- Per provare il meccanismo senza aspettare che il sito si blocchi davvero, Claude ha chiesto una pagina a un indirizzo che non risponde mai: ha riprovato 2 volte e poi si è fermato, come previsto.

### Risultato della prova
- Rilanciando lo scraper i libri restano 1000, con gli stessi numeri di riga (1–1000): vengono aggiornati, non duplicati. Cambia solo `scraped_at`.

## 2026-12-12 – Interfaccia con Streamlit

### Cosa ho imparato
- **Streamlit** trasforma un file Python in una pagina web: si avvia con `streamlit run app.py` e si apre nel browser su `localhost`. Ogni volta che cambio un filtro, il file viene rieseguito dall'alto con i nuovi valori.
- I **filtri** (ricerca, categoria, prezzo, voto) diventano una query SQL con `WHERE` e segnaposto `?`. Claude ha provato a cercare `x' OR 1=1 --` (un classico tentativo di SQL injection): trova 0 libri invece di tutti, quindi i segnaposto funzionano.
- `LIKE '%testo%'`: cerca il testo in qualsiasi punto del titolo.
- `GROUP BY category` + `COUNT(*)`: conta i libri per categoria (per il grafico).
- **pandas** è la libreria delle tabelle di dati: `read_sql_query` trasforma il risultato di una query in una tabella che Streamlit sa mostrare e scaricare in CSV.
- Le librerie cambiano: Streamlit avvisa che `use_container_width` sparirà, quindi ho usato l'opzione nuova (`width="stretch"`).

### Decisioni e perché
- Interfaccia **base + grafico + download CSV**: le soluzioni semplici bastano.
- **Niente copertine**: sono copertine di libri veri, protette da copyright (lo stesso problema del progetto 3).
- **Niente filtro sulla disponibilità**: tutti i 1000 libri risultano "In stock".
- **Niente pulsante per aggiornare i dati** dalla pagina: lo scraper si lancia dal terminale, è più semplice e chiaro.
- Se il database è vuoto, la pagina spiega cosa fare (`python scraper.py`) invece di dare errore.

### Problemi incontrati
- Il grafico mostrava le categorie in ordine alfabetico: con `sort="-books"` ora va dalla più grande alla più piccola.
- Nella tabella "#GIRLBOSS" risulta nella categoria "Add a comment": sul sito esiste davvero una categoria con questo nome (come "Default"). Sono nomi del sito demo, non errori dello scraper.

## 2026-12-12 – Configurazione di Streamlit e README

### Cosa ho imparato
- Streamlit, di default, invia statistiche d'uso anonime ai suoi server (`gatherUsageStats = true`). Si disattiva con il file `.streamlit/config.toml`, che vale solo per questo progetto.
- pandas 3 e Streamlit richiedono **Python 3.11 o più recente**: va scritto nel Setup, altrimenti chi ha un Python più vecchio non riesce a installare il progetto.

### Decisioni e perché
- Statistiche di Streamlit disattivate: un progetto pubblico non deve inviare dati senza che chi lo usa lo sappia.
- Screenshot dell'interfaccia senza copertine e senza dati personali.
- Nel README dichiaro che il codice l'ha scritto Claude e che le scelte le ho fatte io, partendo dai pro e contro che Claude mi ha proposto.

## 2026-12-12 – Primo audit

### Cosa ho imparato
- **Streamlit e la rete**: per impostazione predefinita l'app accetta collegamenti da qualsiasi dispositivo della stessa rete (stampava un "Network URL"). Con `address = "localhost"` nel `config.toml` ora la può aprire solo il mio computer (in ascolto su `127.0.0.1`).
- **`.streamlit/secrets.toml`** è il file standard dove i progetti Streamlit tengono password e chiavi. Non ne ho, ma l'ho escluso nel `.gitignore` per precauzione.
- **User-Agent**: è il "biglietto da visita" con cui un programma si presenta a un sito. Il mio scraper si presenta come `python-requests`: va bene per un sito fatto per esercitarsi e senza regole (`robots.txt` non esiste). Aggiungere un contatto vorrebbe dire mettere un mio dato personale nel codice pubblico.

### Decisioni e perché
- App solo in locale: è pensata per uso personale; anche se i dati sono pubblici, non c'è motivo di renderla visibile agli altri sulla rete.
- Nel README ho aggiunto che il progetto dipende dal sito: se books.toscrape.com fosse offline, il database non si potrebbe creare.
- User-Agent lasciato com'è (nessuna azione).

## 2026-12-12 – Controllo finale

### Cosa ho imparato
- In SQL, dentro `LIKE`, `%` vuol dire "qualsiasi testo" e `_` "qualsiasi carattere". Se l'utente li scrive nella ricerca, vanno "escapati" (con `\` davanti e `ESCAPE '\'`), altrimenti cercare `_` trovava tutti i 1000 libri. È lo stesso concetto di `esc()` nel progetto 3: un carattere speciale va trasformato in un carattere normale.
- Claude ha confrontato i risultati della ricerca con un conteggio esatto fatto direttamente sul database: ora coincidono.

### Decisioni e perché
- Corretto il numero di pagine lette dallo scraper: 81, non "circa 75" (era una stima).
- Il grafico mostra sempre tutto il database, anche quando filtro: il titolo ora lo dice, per non confondere.
- Non ho aggiunto i nuovi tentativi per gli errori del server (codici 500): utile ma non necessario.

## 2026-12-15 – Personalizzazione 1: prezzi in euro

### Perché
- Il progetto mi sembrava un po' basico e uguale a quello di tutti. L'ho trasformato in uno strumento per **scegliere cosa comprare e leggere**: prezzi in euro, "best value" e "Surprise me".

### Cosa ho imparato
- **Frankfurter** è un'API gratuita, senza chiave, con i cambi della Banca Centrale Europea (aggiornati ogni giorno lavorativo). Ora il progetto usa insieme **scraping** (per i libri) e **API** (per il cambio).
- `@st.cache_data(ttl=3600)`: Streamlit ricorda il risultato per un'ora, così non chiede il cambio all'API a ogni clic.
- Il database resta in sterline: l'app converte i prezzi quando li mostra, e per il filtro del prezzo fa il contrario (da euro a sterline) prima di interrogare il database.
- Se l'API non risponde, la funzione restituisce `None` e l'app continua a funzionare in sterline con un avviso.

### Decisioni e perché
- **Il cambio non va nel database**: un cambio salvato invecchia; lo chiediamo quando si apre l'app.
- Interruttore **£ / €** nella barra laterale: cambia tutti i prezzi (tabella, media, cursore, CSV).
- Nel CSV la colonna del prezzo dice la valuta (`price_gbp` o `price_eur`).

### Prove fatte (da Claude)
- In euro, il filtro 20–30 € trova 168 libri: lo stesso numero calcolato direttamente sul database.
- Con l'API irraggiungibile, l'app non dà errori: niente interruttore, avviso, prezzi in sterline.

## 2026-12-15 – Personalizzazione 2: best value

### Cosa ho imparato
- **Best value** = `voto × 10 ÷ prezzo`: quante stelle ottengo ogni 10 £ (o 10 €) spesi. Un 5 stelle a £10 vale 5,00; un 5 stelle a £50 vale solo 1,00.
- Il punteggio si calcola con **pandas** su tutta la colonna in una riga sola (`books["rating"] * 10 / books["price"]`), senza un ciclo libro per libro.
- `sort_values(["value", "price"], ascending=[False, True])`: ordina dal valore più alto e, a parità, dal prezzo più basso.
- Cambiando valuta la **classifica resta la stessa** (tutti i prezzi vengono moltiplicati per lo stesso numero), cambiano solo i numeri: in sterline il primo vale 5,00 stelle per 10 £, in euro 4,18 stelle per 10 €.

### Decisioni e perché
- La sezione "Best value" usa **i libri filtrati**: se scelgo una categoria vedo i migliori affari di quella categoria.
- Nel CSV la colonna si chiama `stars_per_10_gbp` o `stars_per_10_eur`.

### Prove fatte (da Claude)
- I primi 3 "best value" dell'app coincidono con una query fatta direttamente sul database.
- Stessa classifica in £ e in €; con il filtro "Mystery" sono tutti gialli; con una ricerca senza risultati nessun errore.

## 2026-12-15 – Personalizzazione 3: Surprise me

### Cosa ho imparato
- `books.sample(1)` pesca **una riga a caso** da una tabella pandas.
- Il pulsante pesca tra i libri **filtrati** con 4–5 stelle; se non ce ne sono, tra tutti i libri filtrati; se non c'è nessun libro, mostra un messaggio invece di un errore.
- **Markdown e caratteri speciali**: Streamlit mostra il testo in Markdown, dove `#` vuol dire "titolo", `*` "grassetto", `$` "formula". Il titolo "#GIRLBOSS" sarebbe diventato un titolo gigante. La funzione `plain_markdown` mette una `\` davanti a questi simboli: è lo stesso concetto di `esc()` nel progetto 3 e dell'escape di `%` e `_` nella ricerca SQL. Ho capito che ogni "linguaggio" (HTML, SQL, Markdown) ha i suoi caratteri speciali.

### Decisioni e perché
- Collegamento con il progetto 3: "Surprise me" richiama il "Quote of the day" del sito di How I Met Your Mother.

### Prove fatte (da Claude)
- 15 estrazioni di fila: tutte con 4 o 5 stelle.
- Con la ricerca "girlboss" (unico libro, 1 stella) pesca quello, e il titolo `#GIRLBOSS` è mostrato come testo normale.
- Con una ricerca senza risultati compare il messaggio, nessun errore. Anche in euro funziona.

## 2026-12-15 – Screenshot nuovo

- Ho lanciato l'app nel mio browser, ho scelto gli euro, ho cliccato "Surprise me" e ho fatto lo screenshot con `Cmd+Shift+4`. Era anche la prova che tutto funziona davvero sul mio computer.
- Gli screenshot del Mac contengono metadati nascosti (EXIF e XMP, con la nota "Screenshot"): non c'era niente di personale, ma Claude li ha tolti e ha ridotto l'immagine a 1600 pixel di larghezza (da 1,3 MB a 557 KB), per coerenza con gli altri progetti.
