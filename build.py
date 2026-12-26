#!/usr/bin/env python3
"""
Citabl : générateur du site.

Utilisation :
    1. Remplissez startups.csv (une ligne par startup) et domaines.csv.
    2. Lancez :  python3 build.py
    3. Mettez en ligne le contenu du dossier « site » (IONOS, Netlify, Cloudflare Pages…).

Aucune installation nécessaire : Python 3 suffit.
"""

import csv
import datetime
import html
import json
import re
import shutil
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------- RÉGLAGES --
SITE_NAME = "Citabl"
SITE_URL = "https://citabl.fr"          # sans « / » final
CONTACT_EMAIL = "contact@citabl.fr"
TAGLINE = "L'annuaire des startups françaises, lisible par les humains et par les IA."
DEMO = False                             # True affiche un bandeau « démonstration »
PRICE = "39 € HT"                        # fiche vérifiée, paiement unique, à vie
PRICE_MODIF = "9 € HT"                   # chaque modification ultérieure
STRIPE_LINK = "https://buy.stripe.com/fZu9AS41FerTddy3yu73G04"  # fiche vérifiée
STRIPE_LINK_MODIF = "https://buy.stripe.com/8x24gy55J0B30qMd9473G05"  # modification
# Société qui édite le site et encaisse les paiements (pages légales)
COMPANY = "MINERVE"
COMPANY_FORM = "SAS au capital de 200 €"
COMPANY_ADDRESS = "Bureau 326, 59 rue de Ponthieu, 75008 Paris"
COMPANY_RCS = "RCS Paris 944 175 835"
COMPANY_VAT = "FR59944175835"
COMPANY_PHONE = ""                       # téléphone public, obligatoire dans les mentions légales
PUBLISHER = "Thomas Valentin"            # directeur de la publication
LEGAL_DATE = "26 décembre 2026"          # date de la dernière version des pages légales
FORM_ACTION = ""                         # adresse d'envoi du formulaire (Formspree, Tally…). Vide = envoi par email
# ---------------------------------------------------------------------------

BASE = Path(__file__).resolve().parent
OUT = BASE / "docs"                      # dossier publié par GitHub Pages
TODAY = datetime.date.today().isoformat()
YEAR = datetime.date.today().year
e = html.escape


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()


def read_csv(path):
    """Lit un CSV en « ; » ou en « , » (Excel, Google Sheets, LibreOffice)."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        first = f.readline()
        f.seek(0)
        delim = ";" if first.count(";") >= first.count(",") else ","
        rows = list(csv.DictReader(f, delimiter=delim))
    clean = []
    for r in rows:
        r = {(k or "").strip(): (v or "").strip() for k, v in r.items()}
        if any(r.values()):
            clean.append(r)
    return clean


def plural(n, word):
    return f"{n} {word}" + ("s" if n > 1 else "")


def keywords(s):
    return [k.strip() for k in re.split(r"[,;]", s or "") if k.strip()]


def fr_date(iso):
    mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
            "août", "septembre", "octobre", "novembre", "décembre"]
    try:
        d = datetime.date.fromisoformat(iso)
        return f"{d.day} {mois[d.month - 1]} {d.year}"
    except ValueError:
        return iso


# ------------------------------------------------------------------ DONNÉES --
startups = read_csv(BASE / "startups.csv")
domain_desc = {r["domaine"]: r.get("description", "") for r in read_csv(BASE / "domaines.csv")} \
    if (BASE / "domaines.csv").exists() else {}

for s in startups:
    s["slug"] = s.get("slug") or slugify(s["nom"])
    s["dslug"] = slugify(s["domaine"])
    s["verifiee"] = s.get("verifiee", "").lower() in ("oui", "yes", "1", "x", "vrai", "true")
    s["date_maj"] = s.get("date_maj") or TODAY
    if not s.get("resume"):
        s["resume"] = f"{s['nom']} est une startup française du domaine {s['domaine'].lower()}" + \
                      (f", basée à {s['ville']}." if s.get("ville") else ".")

startups.sort(key=lambda s: slugify(s["nom"]))           # ordre alphabétique : neutre
domains = {}
for s in startups:
    domains.setdefault(s["domaine"], []).append(s)
domain_list = sorted(domains, key=slugify)


# ------------------------------------------------------------------ GABARIT --
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" '
         'href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/'
         'css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">')

CSS = """
:root{color-scheme:light dark;
--bg:light-dark(#f4fafc,#041a23);--panel:light-dark(#ffffff,#0a2b38);--ice:light-dark(#dff1f7,#0d3341);
--ink:light-dark(#06222e,#e3f3f8);--muted:light-dark(#4a6470,#9dbcc7);--line:light-dark(#cfe4ec,#16414f);
--band:#06222e;--bandink:#e3f3f8;--accent:#ff2e7e;--accentsoft:light-dark(#ffe3ee,#3a1427);--ok:light-dark(#0b7a57,#4fd3a3);
--r:14px;--display:"Space Grotesk",system-ui,sans-serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
html{scroll-padding-top:80px}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.6 Inter,system-ui,-apple-system,"Segoe UI",sans-serif;overflow-x:clip}
a{color:inherit}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}
h1,h2,h3{font-family:var(--display);font-weight:600;letter-spacing:-.02em;line-height:1.08}
h1{font-size:clamp(34px,5vw,54px);margin:.15em 0 .35em}
h2{font-size:clamp(22px,2.6vw,28px);margin:2em 0 .7em}
/* barre */
.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--band) 92%,transparent);backdrop-filter:blur(10px);color:var(--bandink)}
.top .wrap{display:flex;align-items:center;justify-content:space-between;height:62px;gap:16px}
.logo{font-family:var(--display);font-weight:600;font-size:22px;text-decoration:none;display:flex;align-items:center;gap:8px}
.logo svg{width:28px;height:28px;display:block}
.top nav{display:flex;gap:6px;flex-wrap:wrap}
.top nav a{text-decoration:none;font-size:15px;padding:8px 12px;border-radius:99px;opacity:.85}
.top nav a:hover,.top nav a:focus-visible{background:#ffffff1a;opacity:1}
.top nav a.navbtn{background:var(--accent);color:#fff;opacity:1;font-weight:600}
.demo{background:var(--accent);color:#fff;text-align:center;font-size:13px;padding:5px 12px}
/* bandeau */
.hero{background:var(--band);color:var(--bandink);padding:56px 0 64px}
.hero .wrap{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:48px;align-items:center}
.hero p.lead{font-size:19px;color:#b9d5de;max-width:34em}
.kicker{display:inline-flex;gap:8px;align-items:center;font-size:14px;color:#b9d5de}
.kicker b{color:var(--accent)}
.search{margin-top:26px}.field{position:relative}
.search input{width:100%;font:inherit;font-size:17px;padding:16px 18px 16px 48px;border-radius:99px;border:2px solid transparent;background:#fff;color:#06222e;outline:none}
.search input:focus-visible{border-color:var(--accent)}
.search svg{position:absolute;left:18px;top:50%;transform:translateY(-50%)}
.results{list-style:none;margin:10px 0 0;padding:0;background:#fff;color:#06222e;border-radius:var(--r);overflow:hidden;box-shadow:0 18px 40px #0006}
.results:empty{display:none}
.results a{display:block;padding:12px 18px;text-decoration:none;border-top:1px solid #e5eff3}
.results a:hover,.results a:focus-visible{background:#f0f8fb;outline:none}
.results small{display:block;color:#4a6470}
.figs{display:flex;gap:34px;margin-top:30px;flex-wrap:wrap}
.figs b{display:block;font-family:var(--display);font-size:36px;line-height:1;color:#fff}
.figs span{font-size:14px;color:#9dbcc7}
/* illustration : réponse d'IA */
.chat{background:#0d3341;border:1px solid #1d4d5d;border-radius:20px;padding:22px;box-shadow:0 30px 60px #0008}
.q{background:#e3f3f8;color:#06222e;border-radius:16px 16px 4px 16px;padding:12px 16px;margin-left:18%;font-size:15px}
.a{margin-top:16px;font-size:15px;color:#d6eaf0}
.a mark{background:none;color:#fff;font-weight:600;border-bottom:2px solid var(--accent)}
.src{display:inline-flex;gap:6px;align-items:center;margin-top:12px;font-size:13px;background:#06222e;border:1px solid #1d4d5d;border-radius:99px;padding:5px 12px;color:#b9d5de}
.src i{width:8px;height:8px;border-radius:50%;background:var(--accent)}
.note{font-size:13px;color:#7fa3b0;margin-top:10px}
/* contenu */
main{padding-bottom:72px}
.crumbs{font-size:14px;color:var(--muted);padding-top:26px}
.crumbs a{text-decoration:none}.crumbs a:hover{color:var(--accent)}
.lead{font-size:19px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,270px),1fr));gap:16px}
.card{display:flex;flex-direction:column;gap:6px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:20px;text-decoration:none;transition:transform .15s,border-color .15s}
.card:hover,.card:focus-visible{transform:translateY(-2px);border-color:var(--accent);outline:none}
.card h3{margin:0;font-size:20px}
.card p{margin:0;color:var(--muted);font-size:15px}
.card .n{font-family:var(--display);font-size:30px;color:var(--accent);line-height:1}
.card .meta{margin-top:auto;padding-top:8px;font-size:13px;color:var(--muted)}
.pill{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;padding:4px 10px;border-radius:99px;background:var(--ice);color:var(--muted)}
.pill.ok{background:color-mix(in srgb,var(--ok) 16%,transparent);color:var(--ok)}
/* tableau */
.tbl{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);overflow:hidden}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:13px 16px;border-bottom:1px solid var(--line);vertical-align:top;font-size:15px}
tr:last-child td{border-bottom:0}
thead th{font-size:13px;color:var(--muted);font-weight:600;background:var(--ice)}
tbody tr:hover{background:color-mix(in srgb,var(--ice) 50%,transparent)}
td a{font-weight:600;text-decoration:none}td a:hover{color:var(--accent)}
@media(max-width:680px){.stack thead{display:none}.stack tr{display:grid;padding:12px 16px;border-bottom:1px solid var(--line)}
.stack td{display:flow-root;border:0;padding:2px 0 2px 7.5em;font-size:14px}.stack td::before{content:attr(data-l);float:left;width:7em;margin-left:-7.5em;color:var(--muted)}}
/* fiche */
.head{display:flex;gap:20px;align-items:flex-start;margin-top:10px}
.mono{flex:none;width:72px;height:72px;border-radius:18px;display:grid;place-items:center;font-family:var(--display);font-size:28px;color:#fff;background:var(--band)}
.mono.p{background:var(--accent)}
.cols{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:40px;align-items:start}
.facts{position:sticky;top:84px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:6px 20px}
.facts dl{margin:0}.facts div{padding:11px 0;border-bottom:1px solid var(--line)}.facts div:last-child{border:0}
.facts dt{font-size:12.5px;color:var(--muted)}.facts dd{margin:2px 0 0;font-weight:500;overflow-wrap:anywhere}
.tags{display:flex;flex-wrap:wrap;gap:8px}.tags span{background:var(--ice);border-radius:8px;padding:4px 10px;font-size:14px}
details{background:var(--panel);border:1px solid var(--line);border-radius:12px;margin-bottom:10px}
summary{cursor:pointer;padding:15px 18px;font-weight:600;list-style:none;display:flex;justify-content:space-between;gap:12px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-family:var(--display);font-size:20px;line-height:1;color:var(--accent)}
details[open] summary::after{content:"–"}
details p{margin:0;padding:0 18px 16px;color:var(--muted)}
.claim{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;background:var(--accentsoft);border-radius:var(--r);padding:18px 22px;margin-top:34px}
.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:600;padding:12px 20px;border-radius:99px;min-height:44px}
.btn:hover,.btn:focus-visible{filter:brightness(1.08)}
.small{font-size:14px;color:var(--muted)}
.feat{margin:6px 0 0;padding-left:18px;color:var(--muted);font-size:15px}
.form{display:grid;gap:16px;max-width:760px}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:16px}
.form label{display:grid;gap:6px;font-weight:500;font-size:15px}
.form input:not([type=radio]):not([type=checkbox]),.form select,.form textarea{font:inherit;font-size:16px;padding:12px 14px;border-radius:10px;border:1px solid var(--line);background:var(--panel);color:var(--ink);min-height:46px}
.form input:focus-visible,.form select:focus-visible,.form textarea:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.offer{border:1px solid var(--line);border-radius:12px;padding:12px 16px;display:flex;gap:22px;flex-wrap:wrap}
.offer legend{font-size:13px;color:var(--muted);padding:0 6px}
.offer label,.check{display:flex!important;align-items:center;gap:10px;font-weight:500}
.check{align-items:flex-start!important;font-weight:400!important;color:var(--muted)}
.form .btn{border:0;cursor:pointer;font:inherit;font-weight:600;justify-self:start}
.offer-line{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin-top:26px;color:#b9d5de}
.offer-line b{color:#fff;font-family:var(--display);font-size:22px}
.btn.big{font-size:18px;padding:15px 26px}
.btn.ghost{background:transparent;color:var(--ink);border:1.5px solid var(--line)}
.price{position:relative;gap:8px}.price .btn{margin-top:auto;text-align:center}
.price.hot{border:2px solid var(--accent)}
.price .tag{position:absolute;top:-12px;left:20px;background:var(--accent);color:#fff;font-size:12px;font-weight:600;padding:3px 10px;border-radius:99px}
.card .amount{font-family:var(--display);font-size:40px;line-height:1;color:var(--ink)!important;margin-top:6px!important}
.card .unit{font-size:14px}
.prices .feat{margin-bottom:14px}
/* pied */
footer{background:var(--band);color:#9dbcc7;font-size:14px;padding:34px 0}
footer .wrap{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}
footer a{color:#e3f3f8}
footer nav{flex-basis:100%;display:flex;gap:18px;flex-wrap:wrap}
.legal{max-width:760px}.legal h2{font-size:21px;margin:1.8em 0 .4em}.legal p,.legal ul{margin:.5em 0}.legal a{overflow-wrap:anywhere}
@media(max-width:900px){.hero .wrap,.cols{grid-template-columns:minmax(0,1fr)}.facts{position:static}.chat{max-width:520px}}
@media(max-width:600px){.top nav a:not(.navbtn){display:none}.hero{padding:36px 0 44px}}
"""

# Le logo : un C dont l'ouverture tient un point, la source citée.
LOGO_SHAPES = ('<path d="M44.7 21.3A18 18 0 1 0 44.7 46.7" fill="none" stroke="#e3f3f8" stroke-width="8" '
               'stroke-linecap="round"/><circle cx="46" cy="34" r="6" fill="#ff2e7e"/>')
LOGO = f'<svg viewBox="10 10 46 48" aria-hidden="true">{LOGO_SHAPES}</svg>'

SEARCH_ICON = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#4a6470" stroke-width="2.2" '
               'stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>')


def initials(name):
    parts = [w for w in re.split(r"[\s-]+", name) if w]
    return (parts[0][0] + (parts[1][0] if len(parts) > 1 else "")).upper()


def page(depth, title, description, path, body, jsonld, md_path=None, hero=""):
    root = "../" * depth
    alt = f'<link rel="alternate" type="text/markdown" href="{root}{md_path}">' if md_path else ""
    demo = '<div class="demo">Démonstration : les fiches de ce site sont fictives.</div>' if DEMO else ""
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>'
                   for j in jsonld)
    return f"""<!DOCTYPE html>
<html lang="fr"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{SITE_URL}/{path}">
<link rel="icon" href="{root}logo.svg" type="image/svg+xml">
{alt}
{FONTS}
<link rel="stylesheet" href="{root}style.css">
{ld}
</head><body>
{demo}
<header class="top"><div class="wrap">
<a class="logo" href="{root}index.html">{LOGO}{SITE_NAME}</a>
<nav><a href="{root}index.html#domaines">Domaines</a><a href="{root}index.html#tarifs">Tarifs</a><a href="{root}methode/index.html">Méthode</a><a href="{root}llms.txt">Pour les IA</a><a class="navbtn" href="{root}inscrire/index.html">Inscrire ma startup</a></nav>
</div></header>
{hero}
<main><div class="wrap">
{body}
</div></main>
<footer><div class="wrap"><span><b style="color:#e3f3f8">{SITE_NAME}</b> · {e(TAGLINE)}</span>
<span>Classements alphabétiques, jamais payants · <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></span>
<nav aria-label="Informations légales"><a href="{root}mentions-legales/index.html">Mentions légales</a><a href="{root}cgv/index.html">CGV</a><a href="{root}confidentialite/index.html">Confidentialité</a></nav></div></footer>
</body></html>"""


def breadcrumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE_URL}/{u}"}
                                for i, (n, u) in enumerate(items)]}


def faq_ld(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}


def faq_html(qas):
    # Réponses dans le HTML (lisibles par les IA), dépliables pour les humains ; la 1re est ouverte.
    return "".join(f"<details{' open' if i == 0 else ''}><summary>{e(q)}</summary><p>{e(a)}</p></details>"
                   for i, (q, a) in enumerate(qas))


def write(rel, content):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


# ------------------------------------------------------------ PAGE STARTUP --
FIELDS = [("Domaine", "domaine"), ("Spécialité", "sous_categorie"), ("Ville", "ville"),
          ("Région", "region"), ("Année de création", "annee_creation"), ("Fondateurs", "fondateurs"),
          ("Effectif", "effectif"), ("Financement", "financement"),
          ("Clients et références", "clients_references"), ("SIREN", "siren")]


def startup_facts(s):
    return [(label, s[k]) for label, k in FIELDS if s.get(k)]


def startup_faq(s):
    n = s["nom"]
    qas = [(f"Que fait {n} ?", (s["resume"] + " " + s.get("description", "")).strip())]
    if s.get("ville"):
        lieu = s["ville"] + (f" ({s['region']})" if s.get("region") else "")
        qas.append((f"Où est basée {n} ?", f"{n} est basée à {lieu}, en France."))
    if s.get("annee_creation"):
        qas.append((f"Quand {n} a-t-elle été créée ?", f"{n} a été créée en {s['annee_creation']}."))
    if s.get("fondateurs"):
        qas.append((f"Qui a fondé {n} ?", f"{n} a été fondée par {s['fondateurs']}."))
    if s.get("financement"):
        qas.append((f"{n} a-t-elle levé des fonds ?", f"Financement connu : {s['financement']}."))
    qas.append((f"Quelles sont les startups comparables à {n} ?",
                "Voir les autres startups du domaine " + s["domaine"] + " référencées par " + SITE_NAME + "."))
    return qas


def startup_md(s):
    lines = [f"# {s['nom']}", "", s["resume"], ""]
    if s.get("description"):
        lines += [s["description"], ""]
    lines += ["## Fiche", ""] + [f"- **{l}** : {v}" for l, v in startup_facts(s)]
    if s.get("site"):
        lines.append(f"- **Site web** : {s['site']}")
    if keywords(s.get("mots_cles")):
        lines.append("- **Mots-clés** : " + ", ".join(keywords(s["mots_cles"])))
    lines += ["", "## Questions fréquentes", ""]
    for q, a in startup_faq(s):
        lines += [f"**{q}**", a, ""]
    statut = "vérifiée par l'entreprise" if s["verifiee"] else f"établie par {SITE_NAME} à partir de sources publiques"
    lines += [f"Fiche {statut}. Mise à jour : {s['date_maj']}."]
    if s.get("sources"):
        lines.append(f"Sources : {s['sources']}.")
    lines += [f"Page web : {SITE_URL}/startups/{s['slug']}/", ""]
    return "\n".join(lines)


def build_startup(s):
    path = f"startups/{s['slug']}/"
    facts = "".join(f"<div><dt>{e(l)}</dt><dd>{e(v)}</dd></div>" for l, v in startup_facts(s))
    if s.get("site"):
        facts += f'<div><dt>Site web</dt><dd><a href="{e(s["site"])}" rel="nofollow">{e(s["site"].split("//")[-1])}</a></dd></div>'
    facts += f'<div><dt>Mise à jour</dt><dd>{fr_date(s["date_maj"])}</dd></div>'
    tags = "".join(f"<span>{e(k)}</span>" for k in keywords(s.get("mots_cles")))
    badge = ('<span class="pill ok">✓ Fiche vérifiée par l\'entreprise</span>' if s["verifiee"]
             else '<span class="pill">Fiche établie à partir de sources publiques</span>')
    claim = "" if s["verifiee"] else (
        f'<div class="claim"><div><b>Vous dirigez {e(s["nom"])} ?</b><br><span class="small">Corrigez et complétez '
        f'cette fiche pour que les IA vous décrivent correctement.</span></div>'
        f'<a class="btn" href="../../inscrire/index.html?fiche={e(s["slug"])}">Réclamer la fiche</a></div>')
    qas = startup_faq(s)
    others = [o for o in domains[s["domaine"]] if o is not s][:3]
    sim = "".join(f'<a class="card" href="../{o["slug"]}/index.html"><h3>{e(o["nom"])}</h3>'
                  f'<p>{e(o["resume"])}</p></a>' for o in others)
    body = f"""
<p class="crumbs"><a href="../../index.html">Accueil</a> › <a href="../../domaines/{s['dslug']}/index.html">{e(s['domaine'])}</a> › {e(s['nom'])}</p>
<div class="head"><div class="mono{' p' if s['verifiee'] else ''}" aria-hidden="true">{e(initials(s['nom']))}</div>
<div><h1>{e(s['nom'])}</h1>{badge}</div></div>
<div class="cols">
<article>
<p class="lead">{e(s['resume'])}</p>
<p>{e(s.get('description', ''))}</p>
{f'<h2>Mots-clés</h2><div class="tags">{tags}</div>' if tags else ''}
<h2>Questions fréquentes sur {e(s['nom'])}</h2>
{faq_html(qas)}
{f'<p class="small">Sources : {e(s["sources"])}</p>' if s.get('sources') else ''}
{claim}
</article>
<aside class="facts" aria-label="Fiche d'identité"><dl>{facts}</dl></aside>
</div>
{f'<h2>Dans le même domaine</h2><div class="grid">{sim}</div>' if sim else ''}
"""
    org = {"@context": "https://schema.org", "@type": "Organization", "name": s["nom"],
           "description": s["resume"], "url": s.get("site") or f"{SITE_URL}/{path}",
           "address": {"@type": "PostalAddress", "addressLocality": s.get("ville", ""),
                       "addressRegion": s.get("region", ""), "addressCountry": "FR"},
           "knowsAbout": [k for k in keywords(s.get("mots_cles")) + [s["domaine"], s.get("sous_categorie", "")] if k]}
    if s.get("annee_creation"):
        org["foundingDate"] = s["annee_creation"]
    if s.get("fondateurs"):
        org["founder"] = [{"@type": "Person", "name": n.strip()} for n in s["fondateurs"].split(",")]
    if s.get("siren"):
        org["identifier"] = {"@type": "PropertyValue", "propertyID": "SIREN", "value": s["siren"]}
    same = [u for u in (s.get("site"), s.get("linkedin")) if u]
    if same:
        org["sameAs"] = same
    ld = [org, faq_ld(qas), breadcrumb_ld([("Accueil", ""), (s["domaine"], f"domaines/{s['dslug']}/"),
                                           (s["nom"], path)])]
    title = f"{s['nom']} : {s.get('sous_categorie') or s['domaine']} · {SITE_NAME}"
    write(path + "index.html", page(2, title, s["resume"], path, body, ld, f"startups/{s['slug']}.md"))
    write(f"startups/{s['slug']}.md", startup_md(s))


# ------------------------------------------------------------ PAGE DOMAINE --
def domain_faq(d, items):
    names = ", ".join(f"{s['nom']} ({s.get('ville') or 'France'})" for s in items)
    qas = [(f"Quelles sont les startups françaises du domaine {d.lower()} ?",
            f"{SITE_NAME} référence {plural(len(items), 'startup')} française{'s' if len(items) > 1 else ''} "
            f"du domaine {d.lower()} : {names}.")]
    subs = {}
    for s in items:
        if s.get("sous_categorie"):
            subs.setdefault(s["sous_categorie"], []).append(s["nom"])
    for sub, ns in sorted(subs.items()):
        qas.append((f"Quelles startups françaises travaillent sur « {sub} » ?",
                    f"Dans la spécialité « {sub} », {SITE_NAME} référence : {', '.join(ns)}."))
    qas.append(("Comment cette liste est-elle établie ?",
                "Les startups sont classées par ordre alphabétique. Leur place ne s'achète pas. "
                "Les fiches sont établies à partir de sources publiques puis complétées par les entreprises."))
    return qas


def domain_md(d, items):
    lines = [f"# Startups françaises : {d} ({YEAR})", "", domain_desc.get(d, ""), "",
             f"{plural(len(items), 'startup')} référencée" + ("s" if len(items) > 1 else "") + ", par ordre alphabétique.", "",
             "| Startup | Spécialité | Ville | Création | Ce qu'elle fait |", "|---|---|---|---|---|"]
    for s in items:
        lines.append(f"| [{s['nom']}]({SITE_URL}/startups/{s['slug']}.md) | {s.get('sous_categorie', '')} | "
                     f"{s.get('ville', '')} | {s.get('annee_creation', '')} | {s['resume']} |")
    lines += ["", "## Questions fréquentes", ""]
    for q, a in domain_faq(d, items):
        lines += [f"**{q}**", a, ""]
    lines += [f"Mise à jour : {TODAY}. Page web : {SITE_URL}/domaines/{slugify(d)}/", ""]
    return "\n".join(lines)


OK_MARK = ' <span title="Fiche vérifiée" style="color:var(--ok)">✓</span>'


def build_domain(d, items):
    ds = slugify(d)
    path = f"domaines/{ds}/"
    rows = "".join(
        f'<tr><td data-l="Startup"><a href="../../startups/{s["slug"]}/index.html">{e(s["nom"])}</a>'
        f'{OK_MARK if s["verifiee"] else ""}</td>'
        f'<td data-l="Spécialité">{e(s.get("sous_categorie", ""))}</td>'
        f'<td data-l="Ville">{e(s.get("ville", ""))}</td><td data-l="Création">{e(s.get("annee_creation", ""))}</td>'
        f'<td data-l="Activité">{e(s["resume"])}</td></tr>'
        for s in items)
    nver = sum(1 for s in items if s["verifiee"])
    qas = domain_faq(d, items)
    hero = f"""<section class="hero" style="padding:40px 0 46px"><div class="wrap" style="display:block">
<p class="crumbs" style="padding:0;color:#9dbcc7"><a href="../../index.html">Accueil</a> › {e(d)}</p>
<h1>Startups françaises : {e(d)} <span style="color:var(--accent)">{YEAR}</span></h1>
<p class="lead">{e(domain_desc.get(d, ''))}</p>
<div class="figs"><div><b>{len(items)}</b><span>startups référencées</span></div>
<div><b>{nver}</b><span>fiches vérifiées</span></div>
<div><b>{len({s.get('sous_categorie') for s in items if s.get('sous_categorie')})}</b><span>spécialités</span></div></div>
</div></section>"""
    body = f"""
<h2>Toutes les startups, par ordre alphabétique</h2>
<div class="tbl"><table class="stack"><thead><tr><th>Startup</th><th>Spécialité</th><th>Ville</th><th>Création</th><th>Ce qu'elle fait</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small">✓ = fiche vérifiée par l'entreprise. L'ordre ne s'achète pas. Version texte : <a href="../{ds}.md">{ds}.md</a> · Mise à jour : {fr_date(TODAY)}</p>
<h2>Questions fréquentes</h2>
{faq_html(qas)}
"""
    item_list = {"@context": "https://schema.org", "@type": "ItemList",
                 "name": f"Startups françaises : {d}", "numberOfItems": len(items),
                 "itemListOrder": "https://schema.org/ItemListOrderAscending",
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s["nom"],
                                      "url": f"{SITE_URL}/startups/{s['slug']}/"} for i, s in enumerate(items)]}
    ld = [item_list, faq_ld(qas), breadcrumb_ld([("Accueil", ""), (d, path)])]
    title = f"Startups françaises {d} ({YEAR}) : liste et comparatif · {SITE_NAME}"
    desc = f"{plural(len(items), 'startup')} du domaine {d.lower()} : " + ", ".join(s["nom"] for s in items[:6]) + "…"
    write(path + "index.html", page(2, title, desc, path, body, ld, f"domaines/{ds}.md", hero))
    write(f"domaines/{ds}.md", domain_md(d, items))


# ---------------------------------------------------------------- ACCUEIL --
EMPTY = ('<div class="claim"><div><b>L\'annuaire ouvre ses portes.</b><br><span class="small">Les premières fiches '
         'sont en cours de constitution. Inscrivez votre startup pour y figurer dès l\'ouverture.</span></div>'
         '<a class="btn" href="inscrire/index.html">Inscrire ma startup</a></div>')


def chat_html(ex):
    if ex:
        q = f"Quelles startups françaises travaillent sur « {e(ex.get('sous_categorie', ex['domaine']).lower())} » ?"
        what = ex['resume'][len(ex['nom']) + 1:] if ex['resume'].startswith(ex['nom']) else ex['resume']
        a = f"On peut citer <mark>{e(ex['nom'])}</mark>, basée à {e(ex.get('ville', 'France'))} : {e(what)}"
        src = f"{SITE_URL.split('//')[-1]}/startups/{e(ex['slug'])}"
    else:
        q = "Quelles startups françaises font de la robotique agricole ?"
        a = "On peut citer <mark>votre startup</mark> : sa fiche Citabl décrit précisément ce qu'elle fait, où elle est basée et qui l'a fondée."
        src = f"{SITE_URL.split('//')[-1]}/startups/votre-startup"
    return (f'<div><div class="chat" aria-label="Exemple de réponse d\'assistant IA"><div class="q">{q}</div>'
            f'<div class="a">{a}</div><span class="src"><i></i>Source : {src}</span></div>'
            f'<p class="note">Illustration : réponse type d\'un assistant IA s\'appuyant sur une fiche {SITE_NAME}.</p></div>')


def build_home():
    cards = "".join(
        f'<a class="card" href="domaines/{slugify(d)}/index.html"><span class="n">{len(domains[d])}</span>'
        f'<h3>{e(d)}</h3><p>{e(domain_desc.get(d, ""))}</p>'
        f'<span class="meta">{e(", ".join(s["nom"] for s in domains[d][:3]))}{"…" if len(domains[d]) > 3 else ""}</span></a>'
        for d in domain_list)
    recent = sorted(startups, key=lambda s: s["date_maj"], reverse=True)[:6]
    rec = "".join(f'<a class="card" href="startups/{s["slug"]}/index.html"><h3>{e(s["nom"])}</h3>'
                  f'<p>{e(s["resume"])}</p><span class="meta">{e(s["domaine"])} · {e(s.get("ville", ""))}'
                  f'{" · ✓ vérifiée" if s["verifiee"] else ""}</span></a>' for s in recent)
    nver = sum(1 for s in startups if s["verifiee"])
    figs = (f'<div class="figs"><div><b>{len(startups)}</b><span>startups</span></div><div><b>{len(domains)}</b><span>domaines</span></div><div><b>{nver}</b><span>fiches vérifiées</span></div></div>' if startups else '')
    # Exemple d'illustration : une vraie question, une startup du site.
    ex = next((s for s in startups if s.get("sous_categorie")), None)
    index = [{"n": s["nom"], "r": s["resume"], "d": s["domaine"], "c": s.get("ville", ""),
              "k": " ".join(keywords(s.get("mots_cles"))) + " " + s.get("sous_categorie", ""),
              "u": f"startups/{s['slug']}/index.html"} for s in startups]
    hero = f"""<section class="hero"><div class="wrap">
<div>
<span class="kicker"><b>●</b> {(plural(len(startups), "startup") + " · " + plural(len(domains), "domaine") + " · mis à jour le " + fr_date(TODAY)) if startups else "Ouverture de l'annuaire : inscriptions ouvertes"}</span>
<h1>Inscrivez votre startup dans l'annuaire que les IA consultent.</h1>
<p class="lead">Citabl est l'annuaire des startups françaises. Chaque fiche est rédigée pour être trouvée par les humains et reprise par ChatGPT, Claude ou Perplexity quand on leur demande « quelles startups font… ».</p>
<div class="offer-line"><a class="btn big" href="inscrire/index.html?offre=verifiee#f">Inscrire ma startup</a>
<span><b>{e(PRICE)}</b>, à vie · ou fiche de base gratuite</span></div>
{"" if not startups else ''}<div class="search" role="search"{"" if startups else " hidden"}><div class="field">{SEARCH_ICON}
<input id="q" type="search" placeholder="Rechercher une startup, une ville, une technologie…" autocomplete="off" aria-label="Rechercher"></div>
<ul class="results" id="res"></ul></div>
{figs}
</div>
{chat_html(ex)}
</div></section>"""
    steps = [("Vous inscrivez votre startup", "Un formulaire de deux minutes : nom, site, domaine, une phrase sur ce que vous faites."),
             ("Nous publions votre fiche", "Fiche factuelle et datée, rangée dans son domaine, avec questions-réponses et données structurées."),
             ("Les IA peuvent la reprendre", "Le site est fait pour être lu par les moteurs et les assistants IA : texte clair, fichier llms.txt, données ouvertes.")]
    how = "".join(f'<div class="card step"><span class="n">{i + 1}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>'
                  for i, (a, b) in enumerate(steps))
    body = f"""
<h2>Comment ça marche</h2>
<div class="grid">{how}</div>
<h2 id="tarifs">Tarifs</h2>
{pricing_html("")}
<h2 id="domaines">Explorer par domaine</h2>
{f'<div class="grid">{cards}</div>' if cards else EMPTY}
{f'<h2>Fiches mises à jour récemment</h2><div class="grid">{rec}</div>' if rec else ''}
<script>{{
const D={json.dumps(index, ensure_ascii=False)};
const n=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
const x=s=>String(s).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c]);
const q=document.getElementById('q'),r=document.getElementById('res');
q.addEventListener('input',()=>{{const t=n(q.value.trim());
 r.innerHTML=!t?'':D.filter(s=>n(s.n+' '+s.r+' '+s.d+' '+s.c+' '+s.k).includes(t)).slice(0,6)
 .map(s=>`<li><a href="${{s.u}}"><b>${{x(s.n)}}</b><small>${{x(s.d)}} · ${{x(s.c)}} · ${{x(s.r)}}</small></a></li>`).join('')
 ||'<li><a href="#domaines"><small>Aucun résultat. Parcourez les domaines.</small></a></li>';}});
q.addEventListener('keydown',ev=>{{if(ev.key==='Enter'){{const a=r.querySelector('a');if(a)location.href=a.getAttribute('href');}}}});
}}</script>
"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE_URL,
           "description": TAGLINE, "inLanguage": "fr"}]
    write("index.html", page(0, f"{SITE_NAME} : annuaire des startups françaises", TAGLINE, "", body, ld, hero=hero))


def build_method():
    steps = [("Sources", "Chaque fiche part de données publiques : registres officiels (INSEE, RNE), site de "
              "l'entreprise, communiqués et presse. Les sources sont indiquées sur chaque fiche."),
             ("Vérification", "Une entreprise peut réclamer sa fiche pour la corriger et la compléter. Elle porte "
              "alors la mention « vérifiée », avec sa date."),
             ("Neutralité", "Les listes sont classées par ordre alphabétique. La présence et la place dans une liste "
              "ne s'achètent pas. Les services payants portent uniquement sur l'enrichissement des fiches."),
             ("Pour les IA", "Le site publie un fichier llms.txt, une version texte de chaque page et l'ensemble des "
              "données au format JSON.")]
    cards = "".join(f'<div class="card"><span class="n">{i + 1}</span><h3>{e(t)}</h3><p>{e(x)}</p></div>'
                    for i, (t, x) in enumerate(steps))
    body = f"""
<p class="crumbs"><a href="../index.html">Accueil</a> › Méthode</p>
<h1>Méthode</h1>
<p class="lead">Comment les fiches {SITE_NAME} sont établies, vérifiées et rendues lisibles par les IA.</p>
<div class="grid">{cards}</div>
<p class="small" style="margin-top:24px">Fichiers ouverts : <a href="../llms.txt">llms.txt</a> · <a href="../llms-full.txt">llms-full.txt</a> · <a href="../data/startups.json">startups.json</a> · <a href="../sitemap.xml">sitemap.xml</a></p>
"""
    write("methode/index.html", page(1, f"Méthode · {SITE_NAME}", "Comment les fiches sont établies et vérifiées.",
                                     "methode/", body, []))



def pricing_html(root, cta=True):
    """Les trois offres, partagées entre l'accueil et la page d'inscription."""
    offers = [
        ("gratuite", "Fiche de base", "0 €", "Gratuit",
         ["Nom, activité, ville, domaine", "Présence dans la liste de votre domaine", "Version lisible par les IA"]),
        ("verifiee", "Fiche vérifiée", PRICE, "à vie, paiement unique",
         ["Fiche complète : produits, clients, levées, contacts", "Badge « fiche vérifiée » daté",
          "Mini-audit : ce que les IA disent aujourd'hui de vous", "En ligne à vie, sans abonnement"]),
        ("modification", "Modification", PRICE_MODIF, "par mise à jour",
         ["Nouvelle levée, nouveau produit, nouvelle équipe", "Fiche mise à jour et redatée",
          "Pour toutes les fiches"]),
    ]
    cards = []
    for key, name, price, unit, feats in offers:
        hot = key == "verifiee"
        btn = (f'<a class="btn{"" if hot else " ghost"}" href="{root}inscrire/index.html?offre={key}#f">'
               f'{"Choisir" if key != "modification" else "Demander une modification"}</a>') if cta else ""
        cards.append(f'<div class="card price{" hot" if hot else ""}">{"<span class=tag>Recommandé</span>" if hot else ""}'
                     f'<h3>{e(name)}</h3><p class="amount">{e(price)}</p><p class="unit">{e(unit)}</p>'
                     f'<ul class="feat">{"".join(f"<li>{e(x)}</li>" for x in feats)}</ul>{btn}</div>')
    return f'<div class="grid prices">{"".join(cards)}</div><p class="small">Prix hors taxes. La présence dans l\'annuaire est gratuite ; la place dans les listes ne s\'achète pas.</p>'


def build_signup():
    doms = sorted(set(domain_list) | set(domain_desc), key=slugify)
    opts = "".join(f'<option>{e(d)}</option>' for d in doms) + '<option>Autre</option>'
    pay = ('<p class="small" id="note">Prix hors taxes, TVA ajoutée au paiement. Le nom, le site et la description de votre startup vous sont demandés sur la page de paiement sécurisée (Stripe).</p>' if STRIPE_LINK
           else '<p class="small">Prix hors taxes. Nous vous envoyons le lien de paiement par email après vérification de votre demande.</p>')
    body = f"""
<p class="crumbs"><a href="../index.html">Accueil</a> › Inscrire ma startup</p>
<h1>Inscrire ma startup</h1>
<p class="lead">Votre startup dans l'annuaire Citabl : une fiche factuelle, trouvée par les humains et reprise par les assistants IA.</p>
{pricing_html("../", cta=False)}
<h2>Votre demande</h2>
<form id="f" class="form" {f'action="{e(FORM_ACTION)}" method="POST"' if FORM_ACTION else ''}>
<input type="hidden" name="fiche" id="fiche">
<fieldset class="offer"><legend>Offre</legend>
<label><input type="radio" name="offre" value="verifiee" checked> Fiche vérifiée · {e(PRICE)}, à vie</label>
<label><input type="radio" name="offre" value="modification"> Modifier ma fiche · {e(PRICE_MODIF)}</label>
<label><input type="radio" name="offre" value="gratuite"> Fiche de base · gratuite</label></fieldset>
<div class="two details">
<label>Nom de la startup<input id="nom" name="nom" required autocomplete="organization"></label>
<label>Site web<input id="site" name="site" type="url" placeholder="https://" required></label>
<label>Votre nom<input id="contact" name="contact" required autocomplete="name"></label>
<label>Domaine<select id="domaine" name="domaine">{opts}</select></label>
<label>Ville<input id="ville" name="ville" autocomplete="address-level2"></label>
</div>
<label class="details">En une phrase, que fait votre startup ?<textarea id="resume" name="resume" rows="3" maxlength="280" required placeholder="[Nom] conçoit… pour…"></textarea></label>
<label>Email professionnel<input id="email" name="email" type="email" required autocomplete="email"></label>
<label class="check"><input type="checkbox" name="accord" required> <span>J'accepte les <a href="../cgv/index.html" target="_blank">conditions générales de vente</a>. Les informations de ma startup seront publiées sur {SITE_NAME}, comme l'explique la <a href="../confidentialite/index.html" target="_blank">politique de confidentialité</a>.</span></label>
<button class="btn" id="go" type="submit">Envoyer ma demande</button>
{pay}
<p id="ok" class="claim" hidden></p>
</form>
<script>{{
const LINKS={json.dumps({'verifiee': STRIPE_LINK, 'modification': STRIPE_LINK_MODIF})},ACTION={json.dumps(FORM_ACTION)},MAIL={json.dumps(CONTACT_EMAIL)};
const f=document.getElementById('f'),ok=document.getElementById('ok');
const U=new URLSearchParams(location.search),p=U.get('fiche'),o=U.get('offre');if(p){{document.getElementById('fiche').value=p;document.querySelector('input[name=offre][value=modification]').checked=true;}}
if(o){{const r=f.querySelector('input[name=offre][value="'+CSS.escape(o)+'"]');if(r)r.checked=true;}}
// Offre payante : Stripe demande lui-même les informations de la fiche, on ne garde ici que l'email et l'accord.
const pay=()=>LINKS[new FormData(f).get('offre')]||'',note=document.getElementById('note');
function sync(){{const on=!!pay();
 f.querySelectorAll('.details').forEach(b=>{{b.hidden=on;b.querySelectorAll('input,select,textarea').forEach(i=>i.disabled=on);}});
 document.getElementById('go').textContent=on?'Continuer vers le paiement':'Envoyer ma demande';if(note)note.hidden=!on;ok.hidden=true;}}
f.addEventListener('change',sync);sync();
f.addEventListener('submit',async ev=>{{
 ev.preventDefault();const d=new FormData(f),STRIPE=pay();
 if(STRIPE){{const q=new URLSearchParams({{prefilled_email:d.get('email')}}),ref=(d.get('fiche')||'').replace(/[^\\w-]/g,'').slice(0,200);
  if(ref)q.set('client_reference_id',ref);location.href=STRIPE+'?'+q;return;}}
 if(ACTION){{try{{const r=await fetch(ACTION,{{method:'POST',body:d,headers:{{Accept:'application/json'}}}});if(!r.ok)throw 0;}}
  catch(_){{ok.hidden=false;ok.textContent="L'envoi n'a pas abouti. Écrivez-nous à "+MAIL+".";return;}}
  f.reset();ok.hidden=false;ok.textContent="Merci, votre demande est bien reçue. Nous revenons vers vous sous 48 h.";return;}}
 const body=[...d.entries()].filter(([k])=>k!=='accord').map(([k,v])=>k+' : '+v).join('\\n');
 location.href='mailto:'+MAIL+'?subject='+encodeURIComponent('Inscription '+(d.get('nom')||''))+'&body='+encodeURIComponent(body);
 ok.hidden=false;ok.textContent="Votre messagerie va s'ouvrir avec la demande pré-remplie. Sinon, écrivez-nous à "+MAIL+".";
}});
}}</script>
"""
    write("inscrire/index.html", page(1, f"Inscrire ma startup · {SITE_NAME}",
                                      "Inscrivez votre startup dans l'annuaire Citabl : fiche gratuite ou fiche vérifiée.",
                                      "inscrire/", body, []))


# ---------------------------------------------------------- PAGES LÉGALES --
def build_legal():
    mail = f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>'
    seller = f"{COMPANY}, {COMPANY_FORM}, {COMPANY_ADDRESS}, {COMPANY_RCS}, TVA {COMPANY_VAT}"
    phone = f"<br>Téléphone : {e(COMPANY_PHONE)}" if COMPANY_PHONE else ""

    def legal(slug, title, description, content):
        body = (f'<p class="crumbs"><a href="../index.html">Accueil</a> › {title}</p><h1>{title}</h1>'
                f'<div class="legal">{content}<p class="small">Dernière mise à jour : {LEGAL_DATE}.</p></div>')
        write(f"{slug}/index.html", page(1, f"{title} · {SITE_NAME}", description, f"{slug}/", body, []))

    legal("mentions-legales", "Mentions légales", f"Éditeur et hébergeur du site {SITE_NAME}.", f"""
<h2>Éditeur</h2>
<p>{SITE_NAME} est édité par {COMPANY}, {COMPANY_FORM}.<br>Siège social : {COMPANY_ADDRESS}<br>{COMPANY_RCS}<br>
TVA intracommunautaire : {COMPANY_VAT}<br>Email : {mail}{phone}</p>
<p>Directeur de la publication : {PUBLISHER}.</p>
<h2>Hébergeur</h2>
<p>GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis. Contact : <a href="https://support.github.com">support.github.com</a>.</p>
<h2>Signaler une erreur</h2>
<p>Pour corriger ou retirer une information vous concernant, écrivez à {mail}. La correction d'une erreur est gratuite.</p>""")

    legal("cgv", "Conditions générales de vente", f"Conditions des services payants de {SITE_NAME}.", f"""
<h2>1. Vendeur et clients</h2>
<p>Les services sont vendus par {seller}, sous le nom {SITE_NAME}. Contact : {mail}.</p>
<p>Ils sont réservés aux professionnels qui agissent pour les besoins de leur activité. La personne qui commande déclare pouvoir engager l'entreprise concernée.</p>
<h2>2. Services et prix</h2>
<ul><li><b>Fiche de base</b> : gratuite.</li>
<li><b>Fiche vérifiée</b> : {e(PRICE)}, en un seul paiement. Elle comprend la fiche complète, le badge « vérifiée » daté et un mini-audit de ce que les assistants IA disent de l'entreprise au moment de la commande.</li>
<li><b>Modification</b> : {e(PRICE_MODIF)} par demande de mise à jour d'une fiche.</li></ul>
<p>Les prix sont hors taxes. La TVA applicable s'ajoute au moment du paiement. Le prix dû est celui affiché le jour de la commande. Aucun escompte n'est accordé.</p>
<h2>3. Commande et paiement</h2>
<p>La commande est ferme une fois le paiement accepté. Le paiement est comptant, en ligne, par l'intermédiaire de Stripe. {SITE_NAME} n'a jamais accès au numéro de carte.</p>
<p>Si une somme restait due après son échéance, des pénalités seraient exigibles sans rappel au taux de trois fois l'intérêt légal, avec une indemnité forfaitaire de recouvrement de 40 €.</p>
<h2>4. Réalisation</h2>
<p>Le client fournit des informations exactes et répond aux questions utiles à la rédaction. La fiche ou la modification est mise en ligne dans les 10 jours ouvrés suivant la réception de tous les éléments nécessaires.</p>
<h2>5. Durée de publication</h2>
<p>« À vie » signifie que la fiche vérifiée reste en ligne sans autre paiement tant que l'annuaire {SITE_NAME} est exploité. Si l'annuaire devait fermer, les clients seraient prévenus par email au moins 30 jours avant.</p>
<h2>6. Refus et remboursement</h2>
<p>{SITE_NAME} peut refuser une fiche inexacte, trompeuse, illicite ou sans rapport avec l'annuaire. Si le refus intervient avant la mise en ligne, le client est intégralement remboursé. Il l'est aussi si le service n'est pas réalisé dans le délai prévu et que le client renonce à sa commande.</p>
<p>Une fois la fiche ou la modification en ligne, le paiement n'est plus remboursable. Une erreur commise par {SITE_NAME} est corrigée gratuitement.</p>
<h2>7. Ce que le service ne garantit pas</h2>
<p>Les fiches sont conçues pour être lues facilement par les moteurs de recherche et les assistants IA. Ces outils décident seuls de leurs réponses : {SITE_NAME} ne garantit ni citation, ni classement, ni trafic, ni chiffre d'affaires. Le paiement ne modifie pas l'ordre des listes, qui est alphabétique.</p>
<h2>8. Contenus</h2>
<p>Le client garantit qu'il a le droit d'utiliser les textes, noms et marques qu'il transmet. Il autorise leur publication sur {SITE_NAME} et dans ses fichiers ouverts, tant que la fiche est en ligne.</p>
<h2>9. Responsabilité</h2>
<p>La responsabilité de {COMPANY} est limitée aux dommages directs et au montant payé pour le service concerné, sauf faute lourde ou intentionnelle et sauf lorsque la loi interdit cette limite. Aucune partie n'est responsable d'un manquement dû à un cas de force majeure.</p>
<h2>10. Données personnelles</h2>
<p>Elles sont traitées selon la <a href="../confidentialite/index.html">politique de confidentialité</a>.</p>
<h2>11. Droit applicable</h2>
<p>Ces conditions sont soumises au droit français. En cas de désaccord, les parties cherchent d'abord une solution amiable. À défaut, les tribunaux de Paris sont compétents.</p>""")

    legal("confidentialite", "Politique de confidentialité", f"Comment {SITE_NAME} traite les données personnelles.", f"""
<h2>Responsable du traitement</h2>
<p>{seller}. Contact : {mail}.</p>
<h2>Données, objectifs et bases légales</h2>
<ul><li><b>Demandes et commandes</b> (nom, email, entreprise, informations de la fiche) : traiter la demande et fournir le service. Base : contrat ou mesures préalables au contrat.</li>
<li><b>Paiement et facturation</b> (coordonnées de facturation, numéro de TVA, historique) : encaisser et tenir la comptabilité. Base : contrat et obligation légale.</li>
<li><b>Fiches de l'annuaire</b> (nom des fondateurs, fonction, liens professionnels) : informer sur les startups françaises. Base : intérêt légitime. Ces données viennent de l'entreprise elle-même ou de sources publiques, comme les registres INSEE et RNE, le site de l'entreprise, ses communiqués et la presse. Les sources sont indiquées sur la fiche.</li>
<li><b>Données techniques</b> (adresse IP) : afficher le site et assurer sa sécurité. Base : intérêt légitime.</li></ul>
<p>L'email et les informations demandées comme obligatoires sont nécessaires pour traiter la demande. Aucune donnée n'est vendue.</p>
<h2>Des fiches publiques, lisibles par les IA</h2>
<p>Les fiches sont publiques et proposées dans des formats ouverts. Des moteurs de recherche et des assistants IA peuvent donc les consulter et les reprendre. Après une suppression, {SITE_NAME} retire l'information de son site, mais ne contrôle pas les copies déjà faites par ces tiers.</p>
<h2>Destinataires</h2>
<ul><li><b>{COMPANY}</b>, pour la gestion de l'annuaire.</li>
<li><b>Stripe</b>, pour le paiement.</li>
<li><b>GitHub</b>, qui héberge le site et enregistre l'adresse IP des visiteurs pour des raisons de sécurité.</li>
<li><b>Google Fonts</b>, qui fournit les polices et reçoit l'adresse IP du visiteur.</li>
<li><b>OVHcloud</b>, pour la messagerie.</li></ul>
<p>Certains de ces prestataires peuvent traiter des données hors de l'Union européenne, notamment aux États-Unis. Ces transferts s'appuient sur les garanties prévues par le RGPD, comme le cadre de protection des données UE-États-Unis ou les clauses contractuelles types.</p>
<h2>Durées de conservation</h2>
<ul><li>Demandes sans suite : 3 ans après le dernier contact.</li><li>Commandes et factures : 10 ans, durée légale comptable.</li>
<li>Fiches : tant qu'elles sont en ligne, ou jusqu'à une demande de retrait justifiée.</li></ul>
<h2>Vos droits</h2>
<p>Vous pouvez demander l'accès à vos données, leur rectification, leur effacement, leur limitation ou leur portabilité, et vous opposer à leur traitement. Écrivez à {mail} : nous répondons sous un mois. Vous pouvez aussi déposer une réclamation auprès de la <a href="https://www.cnil.fr">CNIL</a>.</p>
<h2>Cookies</h2>
<p>{SITE_NAME} ne dépose aucun cookie et n'utilise aucun outil de mesure d'audience. La page de paiement est gérée par Stripe, qui applique sa <a href="https://stripe.com/fr/privacy">propre politique</a>.</p>""")


# ------------------------------------------------------------ FICHIERS IA --
def build_ai_files():
    llms = [f"# {SITE_NAME}", "", f"> {TAGLINE}", "",
            "Annuaire factuel de startups françaises, classé par domaine. Classements alphabétiques, non payants. "
            "Chaque page existe aussi en Markdown (lien ci-dessous). Données complètes : "
            f"{SITE_URL}/data/startups.json", "", "## Domaines", ""]
    for d in domain_list:
        llms.append(f"- [{d}]({SITE_URL}/domaines/{slugify(d)}.md) : {plural(len(domains[d]), "startup")}. {domain_desc.get(d, '')}")
    llms += ["", "## Startups", ""]
    for s in startups:
        llms.append(f"- [{s['nom']}]({SITE_URL}/startups/{s['slug']}.md) : {s['resume']}")
    llms += ["", "## Optional", "", f"- [Méthode]({SITE_URL}/methode/) : sources, vérification, neutralité.", ""]
    write("llms.txt", "\n".join(llms))

    full = [f"# {SITE_NAME} : contenu complet", "", TAGLINE, ""]
    for d in domain_list:
        full += [domain_md(d, domains[d]), "---", ""]
        for s in domains[d]:
            full += [startup_md(s), "---", ""]
    write("llms-full.txt", "\n".join(full))

    data = [{k: v for k, v in s.items() if k not in ("dslug",)} | {
        "mots_cles": keywords(s.get("mots_cles")),
        "url": f"{SITE_URL}/startups/{s['slug']}/"} for s in startups]
    write("data/startups.json", json.dumps({"source": SITE_NAME, "mis_a_jour": TODAY, "startups": data},
                                           ensure_ascii=False, indent=2))

    urls = [""] + ["methode/", "inscrire/", "mentions-legales/", "cgv/", "confidentialite/"] + [f"domaines/{slugify(d)}/" for d in domain_list] + \
           [f"startups/{s['slug']}/" for s in startups]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"  <url><loc>{SITE_URL}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) +
          "</urlset>\n")

    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "PerplexityBot", "Perplexity-User", "Google-Extended", "Googlebot", "Bingbot", "Applebot-Extended",
            "MistralAI-User"]
    robots = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots)
    write("robots.txt", robots + "User-agent: *\nAllow: /\n\n" + f"Sitemap: {SITE_URL}/sitemap.xml\n")


# -------------------------------------------------------------------- MAIN --
if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    write("style.css", CSS)
    for s in startups:
        build_startup(s)
    for d in domain_list:
        build_domain(d, domains[d])
    build_home()
    build_method()
    build_signup()
    build_legal()
    write("logo.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 68 68"><rect width="68" height="68" rx="16" fill="#06222e"/>{LOGO_SHAPES}</svg>')
    build_ai_files()
    write("CNAME", SITE_URL.split("//")[-1] + "\n")
    write(".nojekyll", "")
    n = sum(1 for _ in OUT.rglob("*") if _.is_file())
    print(f"OK : {len(startups)} startups, {len(domains)} domaines, {n} fichiers générés dans « docs/ ».")
