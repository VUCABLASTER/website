"""Gemeinsamer Rahmen (Head, Header, Footer) für alle erzeugten Seiten.

`pre` ist der relative Weg zur Website-Wurzel, z. B. "" (Startseite), "../" (eine Ebene tiefer)
oder "/" (404-Seite, die GitHub unter jeder Adresse ausliefert).
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def version(datei):
    """Kurzer Prüfwert einer Datei aus docs/assets – ändert sich bei jeder Änderung, damit Browser nichts Veraltetes zeigen."""
    import hashlib
    p = REPO / 'docs' / 'assets' / datei
    return hashlib.sha1(p.read_bytes()).hexdigest()[:8] if p.exists() else '1'

SPOTIFY = 'https://open.spotify.com/show/3OQW0akZgxBxK4AWFQSKtf'
APPLE = 'https://podcasts.apple.com/de/podcast/vuca-blaster/id1541461336'
LINKEDIN = 'https://www.linkedin.com/showcase/vucablaster/'
DEEZER = 'https://www.deezer.com/show/2000202'
AMAZON = 'https://music.amazon.de/podcasts/3eb46224-be51-446b-a8b1-cc0ab2cd83b0/vuca-blaster'  # TEST MANUEL
MAIL = 'hello@vucablaster.com'
BASE_URL = 'https://vucablaster.de/'

# Archiv verlinken: False = /folgen/ ist erreichbar, aber nicht verlinkt und für Suchmaschinen gesperrt,
# Startseite und Navigation bleiben unverändert. True = Navigation „Folgen“, Archiv-Teaser und
# automatische aktuelle Folge auf der Startseite, Sitemap.
ARCHIV_VERLINKT = True

# Nach dem WORCamp 2026 auf False setzen und neu bauen: entfernt die türkise Leiste über dem Header.
GEWINNSPIEL_LEISTE = False


def leiste(pre):
    if not GEWINNSPIEL_LEISTE:
        return ''
    return (
        '<!-- GEWINNSPIEL-LEISTE:START (nach dem Event in werkzeuge/layout.py abschalten) -->\n'
        f'<a class="gw-strip" href="{pre}worccamp/"><span>Gewinnspiel beim WORCamp 2026:</span> '
        '<strong>Welches Buch nimmst du mit? →</strong></a>\n'
        '<!-- GEWINNSPIEL-LEISTE:ENDE -->\n'
    )


# Texte der Sprachversionen. Deutsch ist die Standardfassung; Englisch liegt unter /en/.
TEXTE = {
    'de': {'skip': 'Zum Inhalt springen', 'nav': 'Hauptnavigation', 'folgen': 'Alle Folgen', 'impulse': 'Impulse',
           'ueber': 'Über uns', 'gast': 'Für Gäste', 'kontakt': 'Kontakt', 'aktuell': 'Aktuelle Folge',
           'claim': 'Die Welt ist komplex. Wir sehen darin Gestaltungsraum.'},
    'en': {'skip': 'Skip to content', 'nav': 'Main navigation', 'folgen': 'All episodes', 'impulse': 'Impulses',
           'ueber': 'About us', 'gast': 'For guests', 'kontakt': 'Contact', 'aktuell': 'Latest episode',
           'claim': 'The world is complex. We see room to shape it.'},
}


def nav_items(pre, lang='de'):
    if lang == 'en':
        # `pre` ist der Weg von der aktuellen Datei zur Wurzel; die englische Fassung liegt unter en/.
        lr = pre + 'en/'
        t = TEXTE['en']
        erster = (f'<a href="{lr}folgen/">{t["folgen"]}</a>' if ARCHIV_VERLINKT
                  else f'<a href="{lr}#aktuell">{t["aktuell"]}</a>')
        return f'''      <li>{erster}</li>
      <li><a href="{lr}impulse/">{t["impulse"]}</a></li>
      <li><a href="{lr}#ueber-uns">{t["ueber"]}</a></li>
      <li class="guest-li"><a class="guest-note" href="{lr}#kontakt">{t["gast"]}</a></li>
      <li><a href="{lr}#kontakt">{t["kontakt"]}</a></li>'''
    home = pre if pre else './'
    ueber = '#ueber-uns' if pre == '' else home + '#ueber-uns'
    kontakt = '#kontakt' if pre == '' else home + '#kontakt'
    spy = (lambda ids: f' data-spy="{ids}"') if pre == '' else (lambda ids: '')  # Hervorhebung beim Scrollen (nur Startseite)
    erster = (f'<a href="{pre}folgen/"{spy("archiv")}>Alle Folgen</a>' if ARCHIV_VERLINKT
              else f'<a href="{"#aktuell" if pre == "" else home + "#aktuell"}">Aktuelle Folge</a>')
    return f'''      <li>{erster}</li>
      <li><a href="{pre}impulse/"{spy("impulse")}>Impulse</a></li>
      <li><a href="{ueber}"{spy("ueber-uns hosts")}>Über uns</a></li>
      <li class="guest-li"><a class="guest-note" href="{kontakt}"{spy("kontakt")}>Für Gäste</a></li>
      <li><a href="{kontakt}"{spy("kontakt")}>Kontakt</a></li>'''


FLAGGE_DE = ('<svg class="flag" viewBox="0 0 30 20" aria-hidden="true" focusable="false">'
             '<rect width="30" height="6.67" fill="#000000"/><rect y="6.67" width="30" height="6.67" fill="#DD0000"/>'
             '<rect y="13.33" width="30" height="6.67" fill="#FFCE00"/></svg>')
FLAGGE_GB = ('<svg class="flag" viewBox="0 0 60 30" aria-hidden="true" focusable="false">'
             '<rect width="60" height="30" fill="#012169"/>'
             '<path d="M0,0 L60,30 M60,0 L0,30" stroke="#FFFFFF" stroke-width="6"/>'
             '<path d="M0,0 L60,30 M60,0 L0,30" stroke="#C8102E" stroke-width="3"/>'
             '<path d="M30,0 V30 M0,15 H60" stroke="#FFFFFF" stroke-width="10"/>'
             '<path d="M30,0 V30 M0,15 H60" stroke="#C8102E" stroke-width="6"/></svg>')


def sprachschalter(pre, lang, alt):
    """Sprachwahl mit Flagge und Sprachname in der eigenen Sprache (Flaggen allein stehen für Länder, nicht Sprachen).
    Die aktuelle Sprache ist mit aria-current markiert. alt = relativer Weg zur Startseite der anderen Sprache."""
    if lang == 'en':
        de_href, en_href = alt, pre + 'en/'
    else:
        de_href, en_href = (pre or './'), alt
    de_cur = ' aria-current="true"' if lang == 'de' else ''
    en_cur = ' aria-current="true"' if lang == 'en' else ''
    return (f'<nav class="lang-switch" aria-label="Sprache wählen">\n'
            f'  <a href="{de_href}" lang="de" hreflang="de"{de_cur}>{FLAGGE_DE}Deutsch</a>\n'
            f'  <a href="{en_href}" lang="en" hreflang="en"{en_cur}>{FLAGGE_GB}English</a>\n'
            f'</nav>\n')


def header(pre, strip=True, lang='de', alt=None):
    """alt = relativer Link auf dieselbe Seite in der anderen Sprache. Ohne alt kein Sprachwechsel."""
    t = TEXTE[lang]
    home = pre + 'en/' if lang == 'en' else (pre if pre else './')
    wechsel = sprachschalter(pre, lang, alt) if alt else ''
    return f'''<a class="skip" href="#inhalt">{t["skip"]}</a>
<div class="page">
{leiste(pre) if strip else ''}
<header class="site-head">
  <a class="wordmark" href="{home}">VUCA Blaster</a>
  <nav class="site-nav" aria-label="{t["nav"]}">
    <ul>
{nav_items(pre, lang)}
    </ul>
  </nav>
{wechsel}</header>
'''


def footer(pre, lang='de'):
    # Impressum und Datenschutz bleiben deutsch (Rechtstexte werden nicht übersetzt) und liegen unter der Wurzel.
    return f'''<footer class="site-foot">
  <div class="foot-top">
    <p class="foot-mark">VUCA Blaster</p>
    <p class="foot-claim">{TEXTE[lang]["claim"]}</p>
    <ul class="foot-links">
      <li><a href="{SPOTIFY}">Spotify</a></li>
      <li><a href="{APPLE}">Apple Podcasts</a></li>
      <li><a href="{DEEZER}">Deezer</a></li>
      <li><a href="{AMAZON}">Amazon Music</a></li>
      <li><a href="{LINKEDIN}">LinkedIn</a></li>
    </ul>
  </div>
  <p class="foot-legal">© 2020–2026 VUCA Blaster · <a href="{pre}impressum/">Impressum</a> · <a href="{pre}datenschutz/">Datenschutz</a></p>
</footer>

</div>
'''


def head(title, pre, canonical='', extra='', lang='de', alternates=None):
    """alternates = (URL der deutschen Fassung, URL der englischen Fassung) für hreflang; None = keine Sprachversion."""
    if canonical.startswith('<'):
        can = canonical if canonical.endswith('\n') else canonical + '\n'
    else:
        can = f'<link rel="canonical" href="{canonical}">\n' if canonical else ''
    if alternates:
        de_url, en_url = alternates
        can += (f'<link rel="alternate" hreflang="de" href="{de_url}">\n'
                f'<link rel="alternate" hreflang="en" href="{en_url}">\n'
                f'<link rel="alternate" hreflang="x-default" href="{de_url}">\n')
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{can}<link rel="icon" href="{pre}favicon.ico" sizes="32x32">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">
<meta name="theme-color" content="#FAFAF7">
<link rel="preload" href="{pre}assets/fonts/bricolage-grotesque-latin-opsz-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}assets/css/style.css?v={version('css/style.css')}">
<script src="{pre}assets/js/nav.js?v={version('js/nav.js')}" defer></script>
{extra}</head>
<body>
'''


def page(title, canonical, pre, h1, body, extra_head='', strip=True, lang='de', alt=None, alternates=None):
    """Unterseite mit kleinem Board als Kopf. body = (Inhalt im Board, Inhalt danach)."""
    return (head(title, pre, canonical, extra_head, lang, alternates) + header(pre, strip, lang, alt) +
            f'''
<main id="inhalt">
<div class="board-sm">
  <h1>{h1}</h1>
{body[0]}</div>
{body[1]}
</main>

''' + footer(pre, lang) + '</body>\n</html>\n')
