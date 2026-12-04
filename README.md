# massimilianobombonati.it — istruzioni

Sito statico generato da uno script Python e pubblicato su GitHub Pages. Nessun database, nessun plugin, nessun cookie.
A ogni modifica del ramo `main` GitHub rigenera e pubblica il sito da solo (`.github/workflows/pages.yml`).

## Cosa c'è

| Cartella / file | A cosa serve |
|---|---|
| `contenuti/interventi/` | **Gli interventi** (un file `.md` per intervento) |
| `contenuti/archivio/` | I 76 post del blog negli anni del Consiglio di Zona 6, 2005–2011 (fuori da Google: noindex) |
| `contenuti/archivio-ritirati/` | I 52 post non pubblicati (dopo maggio 2011, avvisi, testi di altri, alcuni invecchiati male): per rimetterne uno basta spostarlo in `archivio/` |
| `data/sito.json` | Testi di apertura, «Chi sono», social, link a Rete Popolare e La Stoccata, post «da rileggere» |
| `data/media.json` | **Video e puntate de La Stoccata** in cui compaio |
| `data/percorso.json` | Le tappe della pagina Percorso |
| `assets/` | Caratteri (Lora, Inter), stile, immagini, miniature dei video |
| `tools/build.py` | Lo script che genera il sito in `_site/` |

## Aggiungere un intervento

1. Copiare un file in `contenuti/interventi/` e rinominarlo `AAAA-MM-GG-titolo.md`.
2. Nell'intestazione tra le due righe `---` cambiare i campi:
   - `titolo`, `sottotitolo`, `data` (AAAA-MM-GG), `slug` (l'indirizzo: `/slug/`)
   - `tipo`: Articolo, Lettera, Intervista, Ricordo…
   - `fonte` e `link`: dove è uscito (vuoti se è solo sul sito)
   - `firma`: «Nome Cognome, qualifica»; con due firme separarle con ` · `
   - `sintesi`: due righe per la scheda; `citazione`: la frase del riquadro colorato in apertura
   - `evidenza: si` lo mette in apertura (vince il più recente con `si`)
   - `pubblica: no` lo tiene nascosto
3. Sotto l'intestazione il testo, in Markdown: `## Titoletto`, `*corsivo*`, `> citazione`.

Se il giornale ha cambiato il titolo, scriverlo in `titolo_fonte`: compare nella nota «Pubblicato originariamente su…».

## Aggiungere un video o una puntata

In `data/media.json`: per YouTube l'`id` è la parte dopo `watch?v=` (miniatura facoltativa in `assets/video/<id>.jpg`, 480×270); per Spotify l'`id` è la parte dopo `/episode/`. I video si caricano da YouTube in modalità senza cookie solo quando si preme «play».

## Foto

Se si mette una foto quadrata in `assets/img/ritratto.jpg`, compare da sola nel riquadro «Chi sono».

## Provare il sito sul computer

```
pip install markdown
python3 tools/build.py
cd _site && python3 -m http.server 8000     # poi aprire http://localhost:8000
```

## Colori e fascia di campagna

Il sito usa il tema bordeaux (`"tema": "bordeaux"` in `data/sito.json`). Con `"blu"` si passa alla variante blu di Rete Popolare con accenti azzurro Forza Italia. `"fotoApertura": false` toglie la foto dall'apertura. Se si cambia tema vanno aggiornati anche il colore della favicon (`assets/img/favicon.svg`) e l'immagine di condivisione, che si rigenera con `python3 tools/og.py` (modello in `tools/og.html`).

La fascia di campagna sotto l'apertura si accende con `"attiva": "si"` dentro `campagna`. Con `"colore": "azzurro"` diventa azzurra invece che bianca. Il simbolo di lista va in `assets/img/simbolo-lista.png` solo dopo il via libera del partito.

## Archivio del vecchio blog

Per ora non è pubblicato (`"archivioPubblico": false` in `data/sito.json`). I 76 post scelti restano in `contenuti/archivio/`, già corretti nei refusi, con la nota d'apertura in `archivioNota`: per riaprire l'archivio basta scrivere `true`, e tornano la pagina, i singoli post (fuori da Google) e la voce nel menu.

## Vecchi indirizzi

Finché l'archivio non è pubblicato, gli indirizzi dei vecchi post portano alla pagina «non trovata»; se lo si riapre, tornano uguali a quelli di WordPress (`/titolo-del-post/`). `/category/interventi/`, `/category/archivio_storico/`, `/chi-sono/` e `/feed/` rimandano alle nuove pagine.

## Dominio

`CNAME` contiene `www.massimilianobombonati.it`. Nel pannello DNS di Aruba servono:
- `www` → record CNAME verso `<utente>.github.io`
- dominio nudo → record A verso 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153

I record MX della posta non si toccano.

## Statistiche (facoltative)

Per contare le visite senza cookie come su retepopolare.com: creare un sito su GoatCounter e scriverne il nome in `goatcounter` dentro `data/sito.json`.
