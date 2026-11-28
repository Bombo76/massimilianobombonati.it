# Profili social — grafica e testi uniformi al sito

Stessi colori del sito (blu di Rete Popolare, azzurro di Forza Italia), stesso carattere (Lora), stessa foto.

## Immagini

| File | Dove va |
|---|---|
| `foto-profilo-1080.png` | Foto profilo di Facebook, Instagram, LinkedIn e X (le piattaforme la ritagliano a cerchio) |
| `copertina-facebook-1640x624.png` | Immagine di copertina della pagina o del profilo Facebook |
| `copertina-linkedin-1584x396.png` | Immagine di sfondo del profilo LinkedIn |
| `copertina-x-1500x500.png` | Intestazione del profilo X |

Instagram e Substack non hanno copertina: bastano foto e biografia. Su Substack la stessa foto va sia nel profilo sia come logo della pubblicazione.

Per cambiare un testo o un colore: modificare `modello.html` e rilanciare `python3 social/genera.py`.

## Testi (tra parentesi caratteri usati / limite della piattaforma)

**Facebook — Presentazione** (87/101)
Segretario Generale di Rete Popolare. Capo di Gabinetto del Sindaco di Magenta. Milano.

**Instagram — Biografia** (108/150), su quattro righe, link: massimilianobombonati.it
Segretario Generale di Rete Popolare
Capo di Gabinetto del Sindaco di Magenta
Co-host de @la_stoccata
Milano

**X — Biografia** (113/160), sito: massimilianobombonati.it
Segretario Generale di Rete Popolare · Capo di Gabinetto del Sindaco di Magenta · Co-host de La Stoccata · Milano

**LinkedIn — Titolo** (115/220), sito: massimilianobombonati.it
Segretario Generale di Rete Popolare | Capo di Gabinetto del Sindaco di Magenta | Pubblica amministrazione dal 1999

**Substack — Nome della pubblicazione e descrizione**
Nome: Massimiliano Bombonati (oggi è «Bombonati Max»)
Descrizione: Segretario Generale di Rete Popolare. Appunti di politica da Milano.

## In campagna

Quando il partito dà il via libera, «Candidato con Forza Italia» si aggiunge in coda alle biografie di Instagram, X e LinkedIn (lo spazio c'è). Su Facebook non ci sta: la presentazione diventa «Segretario Generale di Rete Popolare. Candidato con Forza Italia a Milano.» (74/101).
