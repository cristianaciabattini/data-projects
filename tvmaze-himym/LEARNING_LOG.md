# Learning log – TVmaze HIMYM

Diario personale del progetto: cosa ho imparato, decisioni prese e perché, domande, problemi.
Serve come base per la sezione "Learning" del README.

## 2026-12-12 – Importazione in Git

### Cosa ho imparato
- Il sito è un unico file `index.html` con tre parti: CSS (stile), HTML (le "schermate", cioè le `<section>`) e JavaScript (la logica).
- L'API TVmaze si usa in due passi: `/singlesearch/shows?q=...` restituisce la serie con il suo `id`; poi `/shows/{id}/episodes` restituisce tutti gli episodi.
- `esc()` e `plain()` rendono sicuri i testi che arrivano dall'API prima di inserirli nella pagina.
- `localStorage` è una piccola memoria del browser: qui salva i giocatori (avatar) e il record del gioco. Resta solo sul computer di chi usa il sito.
- Un file può stare nella cartella del repository senza essere in nessun commit: `git status` lo mostra come "untracked" (`??`).
- `.gitignore` dice a Git quali file ignorare: `.DS_Store` (file nascosto di macOS) è ignorato dalla regola nel `.gitignore` principale.

### Decisioni e perché
- **Primo commit "onesto"**: il sito è nato prima che usassi Git, quindi l'ho importato in un unico commit che lo dice chiaramente nel messaggio.
- **Foto del cast rimossa** (`hymym.jpg`): era una foto promozionale protetta da copyright, con attori riconoscibili. Non la pubblico in un repository pubblico.

### Problemi incontrati
- Senza la foto, il codice cerca ancora `hymym.jpg` in due punti (sfondo e facce del gioco/quiz). Il sito non si rompe (sfondo giallo, pallina gialla con l'iniziale), ma va sistemato al passo successivo usando le immagini di `/shows/{id}/cast`.

### Domande
- Cosa dicono i termini di TVmaze sull'uso delle immagini? → risposta sotto.

## 2026-12-12 – Facce del gioco dalle immagini del cast

### Cosa ho imparato
- I termini di TVmaze: i **dati** dell'API sono CC BY-SA (si usano liberamente citando TVmaze con un link). Sulle **immagini** dicono solo che si possono collegare direttamente al loro server ("hotlink") e che TVmaze non rivendica il copyright delle immagini caricate dagli utenti. Quindi il copyright delle foto resta ai proprietari (spesso lo studio della serie).
- `/shows/{id}/cast` restituisce una lista di attori; ognuno ha `person` (l'attore) e `character` (il personaggio), ciascuno con un'immagine. Ho usato l'immagine del **personaggio**.
- `?.` (optional chaining): legge una proprietà solo se quella prima esiste, così il codice non va in errore se manca un dato.
- `ctx.drawImage(img, sx, sy, sw, sh, dx, dy, dw, dh)`: prende un rettangolo dell'immagine (s = source) e lo disegna nel canvas (d = destination). Con `clip()` su un cerchio diventa una faccia rotonda.
- Un'immagine si carica in modo asincrono: si disegna solo dopo l'evento `onload`.

### Decisioni e perché
- **Hotlink invece di salvare le foto**: nessuna immagine protetta finisce nel repository; TVmaze permette esplicitamente il collegamento diretto.
- **Attribuzione** vicino alle facce (scelta della pallina e risultato del quiz), non solo nella guida agli episodi.
- **Riserva**: se TVmaze non risponde o manca un'immagine, resta la pallina gialla con l'iniziale.

### Problemi incontrati
- Le coordinate del vecchio ritaglio valevano solo per la foto di gruppo. Le immagini TVmaze sono ritratti verticali (210×295): Claude ha guardato dove sta il viso (al centro, circa a 1/3 dell'altezza) e ha usato quelle proporzioni per tutti.

### Limite che resta
- Le foto mostrano comunque gli attori e il loro copyright non è di TVmaze: lo dichiaro nel README.

## 2026-12-12 – Piccole correzioni

### Cosa ho imparato
- `innerHTML` legge il testo come **codice HTML**; `textContent` lo mostra come testo semplice. Se un testo scritto da un utente finisce in `innerHTML` senza essere "escapato", potrebbe inserire HTML o codice nella pagina (si chiama XSS).
- `esc()` trasforma i caratteri speciali (`<`, `>`, `&`, `"`, `'`) in versioni innocue, così vengono mostrati e non eseguiti.

### Decisioni e perché
- Tolto `hymym.jpg` dallo sfondo: la foto non c'è più, il browser la cercava inutilmente (errore 404). Resta il giallo.
- Aggiunto `esc()` al nome del giocatore nel messaggio "Ready, ...?": il nome è scritto dall'utente e nel messaggio di fine partita era già protetto, qui no. Rischio basso (il nome sta solo nel browser di chi gioca), ma ora il codice è coerente.

### Come è stato trovato il problema di esc
- Claude ha cercato nel file tutte le righe con `innerHTML` e `${...}` senza `esc(` e ha controllato da dove arrivava ogni valore.

## 2026-12-12 – README

### Decisioni e perché
- Nel README dichiaro con chiarezza come ho lavorato: le idee sono tutte mie, il codice l'ha scritto Claude, io provavo nel browser e chiedevo le modifiche.
- La sezione Learning contiene solo cose vere e che ho capito davvero, scritte in modo semplice.
- Gli screenshot mostrano solo schermate senza foto (home e citazione), per non mettere immagini protette nel repository.
- Dopo il secondo audit ho aggiunto anche lo screenshot della guida agli episodi, perché è la parte che usa l'API: poster e foto degli episodi sono sostituiti da riquadri grigi solo nello screenshot, il sito non cambia.

## 2026-12-12 – Primo audit

### Cosa ho imparato
- Ogni commit contiene il nome e l'**email dell'autore**, e su GitHub chiunque può vederli. I primi commit del repository, fatti dal sito di GitHub, avevano la mia email personale. Per toglierla ho **riscritto la storia** (`git filter-branch`), sostituendola con l'indirizzo privato che GitHub mi dà (*noreply*), e poi ho inviato la nuova storia a GitHub con un *force push* (un push normale viene rifiutato, perché la storia non coincide più). Riscrivere la storia cambia l'identificativo (hash) di tutti i commit.
- Su GitHub ho attivato "Keep my email addresses private" e "Block command line pushes that expose my email", così non può più succedere.
- **Google Fonts**: quando la pagina carica i font da Google, il browser del visitatore manda il suo indirizzo IP a Google. In Europa è considerato un tema di privacy.

### Decisioni e perché
- Email: riscrivere la storia invece di lasciarla, perché è un dato personale e il PDF chiede di toglierlo dalla storia di Git.
- Google Fonts: li lascio, ma lo dichiaro nel README (è la soluzione più semplice).
