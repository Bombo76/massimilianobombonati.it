#!/usr/bin/env python3
"""Genera il sito statico di massimilianobombonati.it nella cartella _site/.

Uso:  python3 tools/build.py
Richiede soltanto il pacchetto «markdown» (pip install markdown).

Contenuti:
  contenuti/interventi/*.md   gli interventi (testo in Markdown, intestazione tra ---)
  contenuti/archivio/*.html   i post del blog 2005-2018 (testo in HTML)
  data/sito.json              impostazioni, testi di apertura e «Chi sono»
  data/media.json             video e puntate de La Stoccata in cui compaio
  data/percorso.json          le tappe del Percorso
"""
import html, json, re, shutil, sys
from datetime import date
from pathlib import Path

try:
    import markdown
except ImportError:
    sys.exit("Manca il pacchetto markdown: pip install markdown")

ROOT = Path(__file__).resolve().parent.parent

import hashlib
# versione dei file statici: cambia quando cambia il file, così i browser non usano la copia vecchia
VER = {n: hashlib.sha1((ROOT / d / n).read_bytes()).hexdigest()[:8]
       for d, n in [("assets/css", "fonts.css"), ("assets/css", "style.css"), ("assets/js", "app.js"), ("assets/img", "favicon.svg")]}
OUT = ROOT / "_site"
SITO = json.loads((ROOT / "data/sito.json").read_text(encoding="utf-8"))
MEDIA = json.loads((ROOT / "data/media.json").read_text(encoding="utf-8"))
PERCORSO = json.loads((ROOT / "data/percorso.json").read_text(encoding="utf-8"))
BASE = SITO["url"].rstrip("/")
ANNO = date.today().year

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def data_it(s):
    p = s.split("-")
    if len(p) == 2:
        return f"{MESI[int(p[1]) - 1]} {p[0]}"
    return f"{int(p[2])} {MESI[int(p[1]) - 1]} {p[0]}"


def il_data(s):
    """«il 17 luglio» ma «l'8 febbraio» e «l'11 marzo»."""
    d = data_it(s)
    return ("l'" if d.split()[0] in ("8", "11") else "il ") + d


def e(s):
    return html.escape(s or "", quote=True)


def leggi(path):
    """Intestazione tra --- (chiave: valore) e corpo."""
    t = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", t, re.S)
    if not m:
        sys.exit(f"Intestazione mancante in {path}")
    meta = {}
    for riga in m.group(1).splitlines():
        if ":" in riga:
            k, v = riga.split(":", 1)
            meta[k.strip()] = " ".join(v.split())
    return meta, m.group(2)


# ---------------------------------------------------------------- icone
ICONE = {
    "substack": "M22.539 8.242H1.46V5.406h21.08v2.836zM1.46 10.812V24L12 18.11 22.54 24V10.812H1.46zM22.54 0H1.46v2.836h21.08V0z",
    "linkedin": "M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45z",
    "instagram": "M12 2.16c3.2 0 3.58.01 4.85.07 1.17.05 1.8.25 2.23.41.56.22.96.48 1.38.9.42.42.68.82.9 1.38.16.42.36 1.06.41 2.23.06 1.27.07 1.65.07 4.85s-.01 3.58-.07 4.85c-.05 1.17-.25 1.8-.41 2.23-.22.56-.48.96-.9 1.38-.42.42-.82.68-1.38.9-.42.16-1.06.36-2.23.41-1.27.06-1.65.07-4.85.07s-3.58-.01-4.85-.07c-1.17-.05-1.8-.25-2.23-.41a3.72 3.72 0 0 1-1.38-.9 3.72 3.72 0 0 1-.9-1.38c-.16-.42-.36-1.06-.41-2.23C2.17 15.58 2.16 15.2 2.16 12s.01-3.58.07-4.85c.05-1.17.25-1.8.41-2.23.22-.56.48-.96.9-1.38.42-.42.82-.68 1.38-.9.42-.16 1.06-.36 2.23-.41C8.42 2.17 8.8 2.16 12 2.16zM12 0C8.74 0 8.33.01 7.05.07 5.78.13 4.9.33 4.14.63a5.88 5.88 0 0 0-2.13 1.38A5.88 5.88 0 0 0 .63 4.14C.33 4.9.13 5.78.07 7.05.01 8.33 0 8.74 0 12s.01 3.67.07 4.95c.06 1.27.26 2.15.56 2.91.31.79.72 1.46 1.38 2.13a5.88 5.88 0 0 0 2.13 1.38c.76.3 1.64.5 2.91.56C8.33 23.99 8.74 24 12 24s3.67-.01 4.95-.07c1.27-.06 2.15-.26 2.91-.56a5.88 5.88 0 0 0 2.13-1.38 5.88 5.88 0 0 0 1.38-2.13c.3-.76.5-1.64.56-2.91.06-1.28.07-1.69.07-4.95s-.01-3.67-.07-4.95c-.06-1.27-.26-2.15-.56-2.91a5.88 5.88 0 0 0-1.38-2.13A5.88 5.88 0 0 0 19.86.63C19.1.33 18.22.13 16.95.07 15.67.01 15.26 0 12 0zm0 5.84a6.16 6.16 0 1 0 0 12.32 6.16 6.16 0 0 0 0-12.32zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.85a1.44 1.44 0 1 0 0 2.88 1.44 1.44 0 0 0 0-2.88z",
    "facebook": "M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.1 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.5c-1.5 0-1.96.93-1.96 1.89v2.26h3.33l-.53 3.49h-2.8V24C19.62 23.1 24 18.1 24 12.07z",
    "x": "M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.4l-5.8-7.58-6.63 7.58H.48l8.6-9.83L0 1.15h7.59l5.24 6.93 6.07-6.93zm-1.29 19.5h2.04L6.48 3.24H4.3l13.31 17.41z",
    "spotify": "M12 0a12 12 0 1 0 0 24 12 12 0 0 0 0-24zm5.5 17.3a.75.75 0 0 1-1.03.25c-2.82-1.72-6.37-2.11-10.55-1.16a.75.75 0 1 1-.33-1.46c4.57-1.04 8.5-.6 11.66 1.34.35.21.46.67.25 1.03zm1.47-3.27a.94.94 0 0 1-1.29.31c-3.23-1.98-8.15-2.56-11.97-1.4a.94.94 0 1 1-.54-1.8c4.36-1.32 9.78-.68 13.5 1.6.44.27.58.85.3 1.29zm.13-3.4C15.23 8.33 8.84 8.12 5.15 9.24a1.12 1.12 0 1 1-.65-2.15c4.24-1.29 11.29-1.04 15.74 1.6a1.12 1.12 0 0 1-1.14 1.94z",
    "youtube": "M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.2 3.6-6.2 3.6z",
    "whatsapp": "M12 0a12 12 0 0 0-10.4 18L0 24l6.2-1.6A12 12 0 1 0 12 0zm0 21.8a9.8 9.8 0 0 1-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4A9.8 9.8 0 1 1 12 21.8zm5.4-7.3c-.3-.15-1.75-.86-2.02-.96-.27-.1-.47-.15-.67.15-.2.3-.77.96-.94 1.16-.17.2-.35.22-.65.07-.3-.15-1.25-.46-2.38-1.47-.88-.79-1.47-1.76-1.64-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.18.2-.3.3-.5.1-.2.05-.38-.02-.53-.08-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.8.37-.27.3-1.04 1.02-1.04 2.48 0 1.47 1.07 2.88 1.21 3.08.15.2 2.1 3.2 5.08 4.49.71.3 1.27.49 1.7.63.72.23 1.37.2 1.88.12.57-.08 1.75-.72 2-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35z",
}


def icona(nome):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONE[nome]}"/></svg>'


NOMI_SOCIAL = {"facebook": "Facebook", "linkedin": "LinkedIn", "instagram": "Instagram", "x": "X", "substack": "Substack"}


def social():
    out = []
    for k, url in SITO["social"].items():
        if url:
            out.append(f'<a href="{e(url)}" target="_blank" rel="noopener" aria-label="{NOMI_SOCIAL.get(k, k)}">{icona(k)}</a>')
    return '<div class="social">' + "".join(out) + "</div>"


# ---------------------------------------------------------------- impaginazione
# «Video e podcast» solo se in data/media.json ci sono puntate in evidenza; altrimenti «Video»
SEZ_VIDEO = "Video e podcast" if MEDIA.get("podcast") else "Video"
NAV = [("chi-sono", "Chi sono"), ("interventi", "Interventi"), ("video", SEZ_VIDEO),
       ("rete-popolare", "Rete Popolare")] + ([("archivio", "Archivio")] if SITO.get("archivioPubblico") else [])


def pagina(titolo, corpo, *, percorso, descrizione=None, home=False, attuale=None, og_tipo="website", extra_head="", indicizza=True):
    canon = BASE + percorso
    desc = descrizione or SITO["descrizione"]
    pre = "" if home else "/"
    voci = []
    for anc, lab in NAV:
        href = f"/{anc}/" if anc in ("archivio",) else f"{pre}#{anc}"
        if anc == "interventi" and not home:
            href = "/interventi/"
        cur = ' aria-current="page"' if attuale == anc else ""
        voci.append(f'<a href="{href}"{cur}>{lab}</a>')
    voci.append(f'<a class="btn btn--bord btn--sm" href="{e(SITO["retepopolare"])}" target="_blank" rel="noopener">retepopolare.com</a>')
    gc = SITO.get("goatcounter")
    stat = f'<script data-goatcounter="https://{e(gc)}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>' if gc else ""
    tit = titolo if home else f"{titolo} – {SITO['nome']}"
    tema = f' data-tema="{e(SITO["tema"])}"' if SITO.get("tema", "bordeaux") != "bordeaux" else ""
    return f"""<!DOCTYPE html>
<html lang="it"{tema}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(tit)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">{"" if indicizza else chr(10) + '<meta name="robots" content="noindex, follow">'}
<meta property="og:type" content="{og_tipo}">
<meta property="og:title" content="{e(titolo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{BASE}/assets/img/og.png">
<meta property="og:locale" content="it_IT">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/img/favicon.svg?v={VER["favicon.svg"]}" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{e(SITO['nome'])} — Interventi" href="/feed.xml">
<link rel="preload" href="/assets/fonts/lora-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/fonts.css?v={VER["fonts.css"]}">
<link rel="stylesheet" href="/assets/css/style.css?v={VER["style.css"]}">
{extra_head}{stat}
</head>
<body>
<a class="skip" href="#main">Vai al contenuto</a>
<header class="top">
  <div class="wrap top__in">
    <a class="brand" href="/" aria-label="{e(SITO['nome'])}, torna alla prima pagina"><span class="n">Massimiliano</span> <b>Bombonati</b></a>
    <button class="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Apri il menu"><span></span><span></span><span></span></button>
    <nav id="nav" class="nav" aria-label="Sezioni">{''.join(voci)}</nav>
  </div>
</header>
<main id="main">
{corpo}
</main>
{piede(pre)}
<script src="/assets/js/app.js?v={VER["app.js"]}" defer></script>
</body>
</html>
"""


def piede(pre):
    return f"""<footer class="foot" id="contatti">
  <div class="wrap foot__in">
    <div>
      <p class="foot__name">{e(SITO['nome'])}</p>
      <p>{e(SITO['ruolo'])}</p>
      {social()}
    </div>
    <nav class="foot__nav" aria-label="Collegamenti a piè di pagina">
      <a href="/interventi/">Interventi</a>
      <a href="{pre}#video">{SEZ_VIDEO}</a>
      <a href="{pre}#chi-sono">Chi sono</a>
      <a href="/percorso/">Percorso</a>
      {'<a href="/archivio/">Archivio 2005–2011</a>' if SITO.get("archivioPubblico") else ''}
      <a href="{pre}#rete-popolare">Rete Popolare</a>
      <a href="{e(SITO['stoccata']['spotify'])}" target="_blank" rel="noopener">La Stoccata</a>
      <a href="/feed.xml">Feed RSS</a>
    </nav>
  </div>
  <div class="wrap"><p class="foot__sign">© {ANNO} {e(SITO['nome'])} · Sito statico senza cookie{'; visite contate in forma anonima' if SITO.get('goatcounter') else ''}. I video di YouTube si caricano solo quando si preme «play».</p></div>
</footer>"""


# ---------------------------------------------------------------- contenuti
def carica_interventi():
    lista = []
    for f in sorted((ROOT / "contenuti/interventi").glob("*.md")):
        m, corpo = leggi(f)
        if m.get("pubblica", "si").lower() in ("no", "false"):
            continue
        m["html"] = markdown.markdown(corpo, extensions=["extra", "sane_lists", "smarty"])
        m["url"] = f"/{m['slug']}/"
        lista.append(m)
    lista.sort(key=lambda x: x["data"], reverse=True)
    return lista


def carica_archivio():
    lista = []
    for f in sorted((ROOT / "contenuti/archivio").glob("*.html")):
        m, corpo = leggi(f)
        m["html"] = corpo
        m["cat"] = [c.strip() for c in m.get("categorie", "").split(",") if c.strip()]
        m["url"] = f"/{m['slug']}/"
        lista.append(m)
    lista.sort(key=lambda x: x["data"])
    return lista


def scheda_intervento(iv, tag="h3"):
    fonte = f'<span class="pill pill--soft">{e(iv["fonte"].split(" · ")[0])}</span>' if iv.get("fonte") else '<span class="pill pill--soft">Su questo sito</span>'
    sub = f'<p class="sub">{e(iv["sottotitolo"])}</p>' if iv.get("sottotitolo") else ""
    return f"""<a class="q iv" href="{iv['url']}">
  <div class="iv__meta"><span>{e(iv.get('tipo', 'Intervento'))}</span><span aria-hidden="true">·</span><time datetime="{iv['data']}">{data_it(iv['data'])}</time></div>
  <{tag}>{e(iv['titolo'])}</{tag}>{sub}
  <p class="sint">{e(iv.get('sintesi', ''))}</p>
  <div class="iv__foot"><span class="link">Leggi →</span>{fonte}</div>
</a>"""


def evidenza(iv):
    fonte = ""
    if iv.get("link"):
        fonte = f'<a class="btn btn--line" href="{e(iv["link"])}" target="_blank" rel="noopener">Su {e(iv["fonte"].split(" · ")[0])} ↗</a>'
    cit = iv.get("citazione") or iv.get("sintesi", "")
    return f"""<article class="q feat" id="evidenza">
      <div class="feat__txt">
        <p class="eyebrow">In evidenza · {e(iv.get('tipo', 'Intervento'))}</p>
        <h2>{e(iv['titolo'])}</h2>
        {f'<p class="sub">{e(iv["sottotitolo"])}</p>' if iv.get('sottotitolo') else ''}
        <p>{e(iv.get('sintesi', ''))}</p>
        <div class="row-btn"><a class="btn btn--bord" href="{iv['url']}">Leggi l'intervento</a>{fonte}</div>
      </div>
      <div class="feat__q">
        <blockquote>{e(cit)}</blockquote>
        <p class="src">{data_it(iv['data'])}{' · ' + e(iv['fonte']) if iv.get('fonte') else ''}</p>
      </div>
    </article>"""


def newsletter(id_campo="nl-email"):
    nl = SITO.get("newsletter") or {}
    base = (nl.get("substack") or "").rstrip("/")
    if not base:
        return ""
    return f"""<aside class="q nl" aria-labelledby="{id_campo}-t">
  <div class="nl__txt">
    <p class="eyebrow">{icona('substack')}Newsletter</p>
    <h2 id="{id_campo}-t">{e(nl.get('titolo', 'Ricevi i miei interventi'))}</h2>
    <p>{e(nl.get('testo', ''))}</p>
  </div>
  <div class="nl__az">
    <a class="btn btn--bord" href="{e(base)}/subscribe" target="_blank" rel="noopener">{icona('substack')}Iscriviti su Substack</a>
    <p class="nl__nota">Si apre la pagina di Substack, dove pubblico gli stessi interventi: basta lasciare l'email.</p>
  </div>
</aside>"""


def scheda_video(v):
    thumb = ROOT / "assets/video" / f"{v['id']}.jpg"
    img = f'<img src="/assets/video/{v["id"]}.jpg" alt="" loading="lazy" width="480" height="270">' if thumb.exists() else ""
    return f"""<article class="q vid">
  <div class="vid__media" data-yt="{e(v['id'])}">
    <button class="vid__play" type="button" aria-label="Guarda il video: {e(v['titolo'])}"><span></span></button>
    {img}
  </div>
  <div class="vid__body">
    <span class="vid__date">{data_it(v['data'])}{' · ' + e(v['luogo']) if v.get('luogo') else ''}</span>
    <h3>{e(v['titolo'])}</h3>
    <p>{e(v.get('nota', ''))}</p>
    <a class="link" href="https://www.youtube.com/watch?v={e(v['id'])}" target="_blank" rel="noopener">Apri su YouTube ↗</a>
  </div>
</article>"""


def scheda_puntata(p):
    m = re.search(r"St\.?\s*(\d+).*?Ep\.\s*(\d+)", p.get("puntata", ""))
    st, n = (m.group(1), m.group(2)) if m else ("", "")
    return f"""<article class="q vid">
  <div class="vid__media ep__media" data-sp="{e(p['id'])}">
    <button class="vid__play" type="button" aria-label="Ascolta la puntata: {e(p['titolo'])}"><span></span></button>
    <img class="ep__art" src="/assets/img/stoccata-art.jpg" alt="" loading="lazy" width="360" height="360">
    <div class="ep__lab" aria-hidden="true"><small>La Stoccata</small><b>Ep. {n}</b><i>Stagione {st}</i></div>
  </div>
  <div class="vid__body">
    <span class="vid__date">{data_it(p['data'])} · Podcast</span>
    <h3>{e(p['titolo'])}</h3>
    <a class="link" href="https://open.spotify.com/episode/{e(p['id'])}" target="_blank" rel="noopener">Ascolta su Spotify ↗</a>
  </div>
</article>"""


def _num_puntata(p):
    m = re.search(r"St\.?\s*(\d+).*?Ep\.\s*(\d+)", p.get("puntata", ""))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


# ---------------------------------------------------------------- home
def home(interventi, archivio):
    a = SITO["apertura"]
    numeri = "".join(f"<div><dt>{e(n)}</dt><dd>{e(t)}</dd></div>" for n, t in a["numeri"])
    in_ev = next((i for i in interventi if i.get("evidenza", "").lower() == "si"), interventi[0] if interventi else None)
    altri = [i for i in interventi if i is not in_ev][:6]
    foto = ""
    if SITO.get("fotoApertura", True) and (ROOT / "assets/img/ritratto-cerchio.webp").exists():
        foto = ('<picture class="hero__foto"><source srcset="/assets/img/ritratto-cerchio.webp" type="image/webp">'
                '<img src="/assets/img/ritratto-cerchio.jpg" alt="Massimiliano Bombonati" width="640" height="640" fetchpriority="high"></picture>')
    camp = SITO.get("campagna", {})
    attiva = str(camp.get("attiva", "")).lower() in ("si", "true", "1")
    ruolo = SITO["ruolo"] + (f" · {camp['riga_ruolo']}" if attiva and camp.get("riga_ruolo") else "")
    hero = f"""<section class="hero{' hero--foto' if foto else ''}">
  {foto}
  <div class="wrap hero__in">
    <p class="eyebrow">{e(a['eyebrow'])}</p>
    <h1 class="display"><span class="n">Massimiliano</span><span class="c">Bombonati</span></h1>
    <span class="bar" aria-hidden="true"></span>
    <p class="hero__lead">{e(a['lead'])}</p>
    <p class="hero__role">{e(ruolo)}</p>
    <div class="hero__cta">
      <a class="btn btn--light" href="#interventi">Leggi gli interventi</a>
      <a class="btn btn--ghost" href="#video">{SEZ_VIDEO}</a>
    </div>
    {f'<dl class="stats">{numeri}</dl>' if numeri else ''}
  </div>
</section>"""

    blocco_iv = f"""<section class="sec" id="interventi">
  <div class="wrap">
    <div class="head"><div><p class="eyebrow">Articoli, lettere e prese di posizione</p><h2 class="title title--xl">Interventi</h2></div>
    <a class="btn btn--line" href="/interventi/">Tutti gli interventi</a></div>
    <span class="bar" aria-hidden="true"></span>
    {evidenza(in_ev) if in_ev else ''}
    {f'<div class="grid grid--fit iv-altri">{"".join(scheda_intervento(i) for i in altri)}</div>' if altri else ''}
    {newsletter()}
  </div>
</section>""" if in_ev else ""

    cit = SITO.get("citazione")
    fascia = f"""<section class="band" aria-label="Citazione"><div class="wrap"><blockquote>«{e(cit['testo'])}»</blockquote><p>{e(cit['fonte'])}</p></div></section>""" if cit else ""

    video = "".join(scheda_video(v) for v in MEDIA["video"])
    puntate = "".join(scheda_puntata(p) for p in sorted(MEDIA["podcast"], key=_num_puntata, reverse=True))
    blocco_media = f"""<section class="sec sec--alt" id="video">
  <div class="wrap">
    <div class="head"><div><p class="eyebrow">Dove intervengo</p><h2 class="title title--xl">{SEZ_VIDEO}</h2></div>
    <a class="btn btn--line" href="{e(SITO['youtubeRP'])}" target="_blank" rel="noopener">{icona('youtube')}Canale di Rete Popolare</a></div>
    <span class="bar" aria-hidden="true"></span>
    <div class="grid grid--2">{video}</div>
    <p class="yt-note" style="margin-top:14px">I video si caricano da YouTube (modalità senza cookie) solo dopo aver premuto «play».</p>
    {f"""<div class="subhead"><h3>La Stoccata</h3>
      <a class="btn btn--bord btn--sm" href="{e(SITO['stoccata']['spotify'])}" target="_blank" rel="noopener">{icona('spotify')}Tutte le puntate</a></div>
    <div class="grid" style="margin-top:28px">{puntate}</div>""" if puntate else ''}
  </div>
</section>"""

    foto = ROOT / "assets/img/ritratto.jpg"
    img = '<img class="bio__foto" src="/assets/img/ritratto.jpg" alt="Massimiliano Bombonati durante un intervento pubblico" width="209" height="187" loading="lazy">' if foto.exists() else ""
    bio = "".join(f"<p>{t}</p>" for t in SITO["bio"])
    blocco_chi = f"""<section class="sec sec--alt" id="chi-sono">
  <div class="wrap">
    <p class="eyebrow">Due righe</p>
    <h2 class="title title--xl">Chi sono</h2>
    <span class="bar" aria-hidden="true"></span>
    <div class="q bio bio--larga">
      <div class="bio__txt">{bio}
        <div class="row-btn"><a class="btn btn--bord" href="/percorso/">Il mio percorso</a></div>
        {social()}
      </div>
      {img}
    </div>
  </div>
</section>"""

    st = SITO["stoccata"]
    blocco_rp = f"""<section class="sec" id="rete-popolare">
  <div class="wrap">
    <p class="eyebrow">L'impegno di oggi</p>
    <h2 class="title title--xl">Rete Popolare</h2>
    <span class="bar" aria-hidden="true"></span>
    <div class="grid grid--2" style="margin-top:0">
      <article class="q org">
        <span class="org__logo"><img src="/assets/img/logo-rp.png" alt="Logo di Rete Popolare" width="92" height="93" loading="lazy"></span>
        <div>
          <p class="eyebrow">Segretario Generale</p>
          <h3>Rete Popolare</h3>
          <p>L'associazione nata il 23 novembre 2024 per mettere in rete le esperienze culturali e politiche popolari, moderate e liberali che si riconoscono nella tradizione del Popolarismo europeo. Ne sono socio fondatore e Segretario Generale.</p>
          <div class="row-btn"><a class="btn btn--bord" href="{e(SITO['retepopolare'])}" target="_blank" rel="noopener">Vai a retepopolare.com ↗</a></div>
        </div>
      </article>
      <article class="q org org--stoccata" id="stoccata">
        <img src="/assets/img/la-stoccata-cover.jpg" alt="Copertina del podcast La Stoccata" width="120" height="170" loading="lazy">
        <div>
          <p class="eyebrow">Il podcast</p>
          <h3>La Stoccata</h3>
          <p><em>Libere riflessioni irriverenti su spinosa attualità politica.</em> Il podcast di Rete Popolare, in diretta su Clubhouse e poi su Spotify. Ne sono co-host.</p>
          <div class="row-btn">
            <a class="btn btn--bord btn--sm" href="{e(st['spotify'])}" target="_blank" rel="noopener">{icona('spotify')}Spotify</a>
            <a class="btn btn--line btn--sm" href="{e(st['instagram'])}" target="_blank" rel="noopener">{icona('instagram')}@la_stoccata</a>
            <a class="btn btn--line btn--sm" href="{e(st['whatsapp'])}" target="_blank" rel="noopener">{icona('whatsapp')}Canale</a>
          </div>
        </div>
      </article>
    </div>
  </div>
</section>"""

    conteggi = {}
    for p in archivio:
        for c in p["cat"]:
            conteggi[c] = conteggi.get(c, 0) + 1
    cats = "".join(f'<a class="q cat" href="/archivio/#{slug_cat(c)}"><b>{n}</b><span>{e(c)}</span></a>'
                   for c, n in sorted(conteggi.items(), key=lambda x: -x[1]))
    per_slug = {p["slug"]: p for p in archivio}
    scelti = "".join(f'<a class="q pick" href="{p["url"]}"><small>{data_it(p["data"])}</small><h4>{e(p["titolo"])}</h4></a>'
                     for s in SITO.get("archivioScelti", []) if (p := per_slug.get(s)))
    anni = sorted({p["data"][:4] for p in archivio})
    blocco_arch = f"""<section class="sec sec--alt" id="archivio">
  <div class="wrap">
    <div class="head"><div><p class="eyebrow">Il blog {anni[0]}–{anni[-1]}</p><h2 class="title title--xl">Dal vecchio blog</h2></div>
    <a class="btn btn--bord" href="/archivio/">Sfoglia l'archivio</a></div>
    <span class="bar" aria-hidden="true"></span>
    <p class="lead narrow">{len(archivio)} scritti dagli anni del Consiglio di Zona 6, della Regione e del Nuovo Centrodestra: la memoria di un impegno, conservata così com'era.</p>
    <div class="cats">{cats}</div>
    <div class="subhead"><h3>Da rileggere</h3></div>
    <div class="picks">{scelti}</div>
  </div>
</section>"""

    fascia_camp = ""
    if attiva:
        sim = camp.get("simbolo", "")
        simbolo = (f'<img class="camp__sim" src="/{e(sim)}" alt="Simbolo di {e(camp.get("lista", ""))}" width="96" height="96">'
                   if sim and (ROOT / sim).exists() else f'<span class="camp__lista">{e(camp.get("lista", ""))}</span>')
        bott = camp.get("bottone") or {}
        cls = "camp camp--azz" if camp.get("colore") == "azzurro" else "camp"
        fascia_camp = f"""<section class="{cls}" aria-label="Candidatura">
  <div class="wrap camp__in">
    {simbolo}
    <div class="camp__txt"><p class="eyebrow">{e(camp.get('etichetta', ''))}</p><h2>{e(camp.get('titolo', ''))}</h2><p>{e(camp.get('testo', ''))}</p></div>
    {f'<a class="btn btn--bord" href="{e(bott["link"])}">{e(bott["testo"])}</a>' if bott.get('link') else ''}
  </div>
</section>"""
    corpo = hero + fascia_camp + blocco_chi + blocco_iv + fascia + blocco_media + blocco_rp
    ld = json.dumps({"@context": "https://schema.org", "@type": "Person", "name": SITO["nome"], "url": BASE + "/",
                     "jobTitle": "Segretario Generale di Rete Popolare",
                     "affiliation": {"@type": "Organization", "name": "Rete Popolare", "url": SITO["retepopolare"]},
                     "sameAs": [u for u in SITO["social"].values() if u]}, ensure_ascii=False)
    return pagina(f"{SITO['nome']} — {SITO['ruolo'].split(' · ')[0]}", corpo, percorso="/", home=True,
                  extra_head=f'<script type="application/ld+json">{ld}</script>\n')


def slug_cat(c):
    return re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")


# ---------------------------------------------------------------- pagine interne
def phero(eyebrow, titolo, sotto=""):
    return f"""<section class="phero">
  <div class="wrap"><div class="phero__in">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{e(titolo)}</h1>
    {f'<p class="sub">{e(sotto)}</p>' if sotto else ''}
  </div></div>
</section>"""


def pagina_intervento(iv, prec, succ):
    firma = iv.get("firma", SITO["nome"])
    parti = [x.strip() for x in firma.split("·")]
    firme = "".join(f"<p class='firma'>{e(p.split(',')[0])}<small>{e(','.join(p.split(',')[1:]).strip())}</small></p>" if "," in p else f"<p class='firma'>{e(p)}</p>" for p in parti)
    fonte = ""
    if iv.get("link"):
        tf = f" con il titolo «{e(iv['titolo_fonte'])}»" if iv.get("titolo_fonte") else ""
        fonte = f"""<div class="q fonte"><p>Pubblicato originariamente su <b>{e(iv['fonte'])}</b> {il_data(iv['data'])}{tf}.</p>
<a class="btn btn--line btn--sm" href="{e(iv['link'])}" target="_blank" rel="noopener">Leggi sull'originale ↗</a></div>"""
    pager = ""
    if prec or succ:
        pager = '<nav class="pager" aria-label="Altri interventi">'
        pager += f'<a class="q" href="{succ["url"]}"><small>← Più recente</small><span>{e(succ["titolo"])}</span></a>' if succ else "<span></span>"
        pager += f'<a class="q nx" href="{prec["url"]}"><small>Precedente →</small><span>{e(prec["titolo"])}</span></a>' if prec else ""
        pager += "</nav>"
    corpo = phero(f"{e(iv.get('tipo', 'Intervento'))} · {data_it(iv['data'])}", iv["titolo"], iv.get("sottotitolo", "")) + f"""
<div class="wrap page"><div class="read">
  <article class="q art">{iv['html']}{firme}</article>
  {fonte}
  {newsletter()}
  <nav class="segui" aria-label="Seguimi sui social">{social()}</nav>
  {pager}
  <div class="more"><a class="btn btn--bord" href="/interventi/">Tutti gli interventi</a></div>
</div></div>"""
    return pagina(iv["titolo"], corpo, percorso=iv["url"], descrizione=iv.get("sintesi"), attuale="interventi", og_tipo="article")


def pagina_post(p, prec, succ):
    tags = "".join(f'<a class="pill pill--line" href="/archivio/#{slug_cat(c)}">{e(c)}</a>' for c in p["cat"])
    pager = '<nav class="pager" aria-label="Altri post">'
    pager += f'<a class="q" href="{prec["url"]}"><small>← Post precedente</small><span>{e(prec["titolo"])}</span></a>' if prec else "<span></span>"
    pager += f'<a class="q nx" href="{succ["url"]}"><small>Post successivo →</small><span>{e(succ["titolo"])}</span></a>' if succ else ""
    pager += "</nav>"
    corpo = phero(f"Archivio del blog · {data_it(p['data'])}", p["titolo"]) + f"""
<div class="wrap page"><div class="read">
  <article class="q art">
    <p class="archnote">Dal blog degli anni in Consiglio di Zona 6, pubblicato {il_data(p['data'])}. Alcune immagini e alcuni allegati di allora non sono più disponibili.</p>
    {p['html']}
    <div class="tags">{tags}</div>
  </article>
  {pager}
  <div class="more"><a class="btn btn--bord" href="/archivio/">Torna all'archivio</a></div>
</div></div>"""
    testo = re.sub(r"<[^>]+>", " ", p["html"])
    testo = re.sub(r"\s+", " ", html.unescape(testo)).strip()
    desc = (testo[:155].rsplit(" ", 1)[0] + "…") if len(testo) > 155 else testo
    return pagina(p["titolo"], corpo, percorso=p["url"], descrizione=desc, attuale="archivio", og_tipo="article", indicizza=False)


def pagina_interventi(interventi):
    corpo = phero("Gli interventi", "Interventi", "Articoli, lettere e prese di posizione.") + f"""
<div class="wrap page"><div class="grid" style="margin-top:0">{''.join(scheda_intervento(i, 'h2') for i in interventi)}</div>{newsletter()}</div>"""
    return pagina("Interventi", corpo, percorso="/interventi/", attuale="interventi")


def pagina_percorso():
    sez = ""
    for t in PERCORSO["tappe"]:
        sez += f'<section><p class="anni">{e(t["anni"])}</p><h2>{e(t["titolo"])}</h2>' + "".join(f"<p>{x}</p>" for x in t["testo"]) + "</section>"
    corpo = phero("Chi sono", "Percorso", "Venticinque anni di amministrazione pubblica, dal Consiglio di Zona 6 a Rete Popolare.") + f"""
<div class="wrap page"><div class="read"><article class="q art perc">{sez}</article>
<div class="more"><a class="btn btn--bord" href="/#chi-sono">Torna a Chi sono</a></div></div></div>"""
    return pagina("Percorso", corpo, percorso="/percorso/", attuale="chi-sono")


def pagina_archivio(archivio):
    cats = sorted({c for p in archivio for c in p["cat"]})
    chips = '<button type="button" aria-pressed="true" data-cat="">Tutti</button>' + "".join(
        f'<button type="button" aria-pressed="false" data-cat="{slug_cat(c)}">{e(c)}</button>' for c in cats)
    anni = {}
    for p in archivio:
        anni.setdefault(p["data"][:4], []).append(p)
    blocchi = ""
    for anno in sorted(anni, reverse=True):
        righe = "".join(
            f'<li data-cat="{" ".join(slug_cat(c) for c in p["cat"])}"><time datetime="{p["data"]}">{int(p["data"][8:10])} {MESI[int(p["data"][5:7]) - 1][:3]}</time>'
            f'<a href="{p["url"]}">{e(p["titolo"])}</a><span class="c">{e(" · ".join(p["cat"]))}</span></li>'
            for p in sorted(anni[anno], key=lambda x: x["data"], reverse=True))
        n = len(anni[anno])
        blocchi += f'<section class="q yr" data-anno="{anno}"><h2>{anno} <small>{n} {"post" if n == 1 else "post"}</small></h2><ul>{righe}</ul></section>'
    corpo = phero(f"Il blog {min(anni)}–{max(anni)}", "Archivio storico", SITO.get("archivioSottotitolo", "")) + f"""
<div class="wrap page"><div class="read" style="max-width:900px">
  <div class="q art" style="margin-bottom:26px"><p style="margin:0">{SITO.get("archivioNota", "")}</p></div>
  <div class="q" style="padding:20px 22px;margin-bottom:26px">
    <div class="filters"><div class="chips" role="group" aria-label="Filtra per tema">{chips}</div>
    <input class="search" type="search" placeholder="Cerca nei titoli…" aria-label="Cerca nei titoli"></div>
    <p class="small" id="archCount" aria-live="polite" style="margin:0"></p>
  </div>
  <div id="arch">{blocchi}</div>
  <p class="q empty" id="archEmpty" hidden>Nessun post corrisponde alla ricerca.</p>
</div></div>"""
    return pagina("Archivio storico", corpo, percorso="/archivio/", attuale="archivio", indicizza=False,
                  descrizione=f"Il blog di Massimiliano Bombonati negli anni del Consiglio di Zona 6, dal {min(anni)} al {max(anni)}.")


def rinvio(dest):
    return f"""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>Spostato</title>
<link rel="canonical" href="{BASE}{dest}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={dest}">
</head><body><p>La pagina si è spostata: <a href="{dest}">{BASE}{dest}</a></p></body></html>"""


def feed(interventi):
    items = ""
    for iv in interventi[:20]:
        d = date.fromisoformat(iv["data"])
        pub = d.strftime("%a, %d %b %Y 08:00:00 +0100")
        items += f"""<item><title>{e(iv['titolo'])}</title><link>{BASE}{iv['url']}</link><guid>{BASE}{iv['url']}</guid><pubDate>{pub}</pubDate><description>{e(iv.get('sintesi', ''))}</description></item>"""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{e(SITO['nome'])} — Interventi</title><link>{BASE}/</link><description>{e(SITO['descrizione'])}</description><language>it-it</language>{items}</channel></rss>
"""


# ---------------------------------------------------------------- costruzione
def scrivi(rel, testo):
    p = OUT / rel.lstrip("/")
    if rel.endswith("/"):
        p = p / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(testo, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for f in ("CNAME", ".nojekyll"):
        if (ROOT / f).exists():
            shutil.copy(ROOT / f, OUT / f)

    interventi = carica_interventi()
    archivio = carica_archivio()
    slugs = [x["slug"] for x in interventi + archivio]
    doppi = {s for s in slugs if slugs.count(s) > 1}
    if doppi:
        sys.exit(f"Slug ripetuti: {doppi}")

    scrivi("/", home(interventi, archivio))
    scrivi("/interventi/", pagina_interventi(interventi))
    scrivi("/percorso/", pagina_percorso())
    if not SITO.get("archivioPubblico"):
        archivio = []
    else:
        scrivi("/archivio/", pagina_archivio(archivio))
    for i, iv in enumerate(interventi):
        succ = interventi[i - 1] if i > 0 else None
        prec = interventi[i + 1] if i + 1 < len(interventi) else None
        scrivi(iv["url"], pagina_intervento(iv, prec, succ))
    for i, p in enumerate(archivio):
        prec = archivio[i - 1] if i > 0 else None
        succ = archivio[i + 1] if i + 1 < len(archivio) else None
        scrivi(p["url"], pagina_post(p, prec, succ))

    # indirizzi del vecchio sito WordPress
    scrivi("/category/interventi/", rinvio("/interventi/"))
    scrivi("/category/archivio_storico/", rinvio("/archivio/" if SITO.get("archivioPubblico") else "/"))
    scrivi("/chi-sono/", rinvio("/#chi-sono"))
    scrivi("/feed/", rinvio("/feed.xml"))

    corpo404 = phero("Errore 404", "Pagina non trovata", "L'indirizzo potrebbe essere cambiato con il nuovo sito.") + """
<div class="wrap page"><div class="read"><div class="q art"><p>Dalla prima pagina trovi gli interventi e i video.</p>
<div class="row-btn"><a class="btn btn--bord" href="/">Prima pagina</a><a class="btn btn--line" href="/interventi/">Interventi</a></div></div></div></div>"""
    (OUT / "404.html").write_text(pagina("Pagina non trovata", corpo404, percorso="/404.html"), encoding="utf-8")
    (OUT / "feed.xml").write_text(feed(interventi), encoding="utf-8")
    urls = ["/", "/interventi/", "/percorso/"] + [x["url"] for x in interventi]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                     + "".join(f"<url><loc>{BASE}{u}</loc></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    print(f"Fatto: {len(interventi)} interventi, archivio {'pubblicato: ' + str(len(archivio)) + ' post' if archivio else 'non pubblicato'} → {OUT}")


if __name__ == "__main__":
    main()
