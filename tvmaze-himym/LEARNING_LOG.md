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
- Cosa dicono i termini di TVmaze sull'uso delle immagini? (da verificare)
