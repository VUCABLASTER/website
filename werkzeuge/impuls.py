"""Impulse: kurze Gäste-Botschaften als Post-it-Wand mit Video.

Daten: inhalte/impulse/*.json. Erscheint nur, wenn "freigegeben": true.
Englische Fassung: inhalte/impulse-en.json (Übersetzungen, Entwurf). Impulse ohne Übersetzung erscheinen nicht auf Englisch.
Erzeugt: docs/impulse/ (Deutsch) und docs/en/impulse/ (Englisch) sowie den Teaser auf der Startseite.
Der Video-Player lädt erst nach Klick (youtube-nocookie), erst dann fließen Daten an YouTube.
"""
import json, html, shutil
from pathlib import Path
from layout import REPO, BASE_URL, head, header, footer

ORDNER = REPO / 'inhalte' / 'impulse'
EN_DATEI = REPO / 'inhalte' / 'impulse-en.json'
esc = lambda s: html.escape(str(s or ''), quote=True)

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;900&family=Caveat:wght@600;700&display=swap" rel="stylesheet">\n')

# Alle festen Texte der Impuls-Seiten und des Teasers, je Sprache.
T = {
    'de': {'kicker': 'Kurz gedacht.', 'h1': 'Kurz gedacht.', 'sub': 'Impulse to go',
           'intro': 'Gedanken unserer Gäste, die du sofort mitnehmen kannst.', 'mit': 'mit',
           'mehr': 'Zum Impuls auf YouTube', 'folge': 'Zur ganzen Folge', 'folgt': 'Folge folgt',
           'laden': 'Video laden · Daten werden erst dann an YouTube übertragen',
           'laden_aria': 'Video „{t}“ laden und abspielen', 'zitat': '', 'alle': 'Alle Impulse',
           'leer': 'Noch keine Impulse veröffentlicht.', 'titel': 'Impulse – VUCA Blaster',
           'pfad': 'impulse/', 'q': ('„', '“')},
    'en': {'kicker': 'Short thoughts.', 'h1': 'Short thoughts.', 'sub': 'Impulses to go',
           'intro': 'Thoughts from our guests that you can take with you right away.', 'mit': 'with',
           'mehr': 'Watch the impulse on YouTube', 'folge': 'Full episode (in German)', 'folgt': 'Episode coming soon',
           'laden': 'Load video · data is sent to YouTube only after you click',
           'laden_aria': 'Load and play video “{t}”', 'zitat': 'Translation from the German original',
           'alle': 'All impulses', 'leer': 'No impulses published yet.', 'titel': 'Impulses – VUCA Blaster',
           'pfad': 'en/impulse/', 'q': ('“', '”')},
}

STIL = """<style>
.impuls-wrap{max-width:1120px;margin:0 auto;padding:36px 32px 80px}
.impuls-h1{font-family:"Archivo",sans-serif;font-weight:900;font-size:clamp(48px,8vw,88px);line-height:.95;letter-spacing:-.03em;margin:0 0 4px}
.impuls-sub{font-family:"Caveat",cursive;font-size:64px;line-height:1;margin:0 0 8px;color:var(--c-ink)}
.impuls-intro{font-size:18px;max-width:60ch;margin:0 0 56px;opacity:.85}
.impuls-wall{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:56px 36px;list-style:none;margin:0;padding:0}
.impuls-note{position:relative;background:#fff1a8;padding:26px 22px 24px;box-shadow:0 10px 18px rgba(0,0,0,.09),0 2px 4px rgba(0,0,0,.06);transform:rotate(var(--r,0deg));transition:transform .3s cubic-bezier(.2,.7,.2,1),box-shadow .3s ease;display:flex;flex-direction:column;gap:14px;color:#161616}
.impuls-note--pink{background:#f6cfe0}
.impuls-note:nth-child(odd){--r:-1.2deg}
.impuls-note:nth-child(even){--r:1deg}
.impuls-note:hover,.impuls-note:focus-within{transform:rotate(0) translateY(-6px);box-shadow:0 22px 30px rgba(0,0,0,.15)}
.impuls-tape{position:absolute;top:-14px;left:50%;width:100px;height:28px;background:rgba(232,221,190,.9);transform:translateX(-50%) rotate(-3deg);box-shadow:0 1px 2px rgba(0,0,0,.08)}
.impuls-video{position:relative;width:100%;aspect-ratio:16/9;border:2px solid #161616;background:repeating-linear-gradient(45deg,#e9e9df 0 10px,#f3f3eb 10px 20px)}
.impuls-video iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.impuls-cover{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.impuls-play{position:absolute;inset:0;width:100%;height:100%;border:0;background:transparent;cursor:pointer;font:inherit;color:#161616;padding:0}
.impuls-play span.kreis{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:56px;height:56px;border-radius:50%;background:#161616;display:grid;place-items:center;transition:transform .25s ease}
.impuls-play:hover span.kreis{transform:translate(-50%,-50%) scale(1.08)}
.impuls-play span.kreis::after{content:"";border-left:16px solid #fff;border-top:10px solid transparent;border-bottom:10px solid transparent;margin-left:4px}
.impuls-play .hinweis{position:absolute;left:10px;right:10px;bottom:10px;background:#fff;font-size:12px;padding:3px 8px;text-align:left}
.impuls-t{font-family:"Archivo",sans-serif;font-size:22px;line-height:1.15;margin:0;font-weight:700}
.impuls-g{font-size:14px;margin:0;opacity:.8}
.impuls-g a{color:inherit}
.impuls-lern{font-family:"Caveat",cursive;font-size:25px;line-height:1.15;margin:0}
.impuls-btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:auto}
.impuls-btn{display:inline-block;text-decoration:none;color:#161616;border:2px solid #161616;background:transparent;font-weight:600;font-size:15px;padding:9px 16px;transition:background .2s ease,color .2s ease}
.impuls-btn:hover{background:#161616;color:#fff}
.impuls-btn--gestrichelt{border-style:dashed}
.impuls-btn--aus{border-style:dashed;opacity:.55;cursor:not-allowed}
.impuls-btn--aus:hover{background:transparent;color:#161616}
@media (max-width:760px){.impuls-wrap{padding:28px 20px 64px}.impuls-sub{font-size:44px}}
@media (prefers-reduced-motion:reduce){.impuls-note,.impuls-play span.kreis{transition:none!important}}
</style>
"""

SKRIPT = """<script>
(function () {
  document.querySelectorAll('[data-impuls-video]').forEach(function (box) {
    var id = box.getAttribute('data-impuls-video');
    var btn = box.querySelector('[data-impuls-load]');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1';
      f.title = box.getAttribute('data-title') || 'Video';
      f.allow = 'accelerometer; autoplay; encrypted-media; picture-in-picture';
      f.allowFullscreen = true;
      box.replaceChildren(f);
    });
  });
})();
</script>
"""


def laden(lang='de'):
    """Nur freigegebene Impulse mit Video-ID, nach Dateiname sortiert.
    Englisch: nur Impulse mit Übersetzung in inhalte/impulse-en.json; Titel, Rolle und Zitat kommen von dort."""
    liste = []
    en = json.loads(EN_DATEI.read_text(encoding='utf-8')) if EN_DATEI.exists() else {}
    if ORDNER.exists():
        for p in sorted(ORDNER.glob('*.json')):
            d = json.loads(p.read_text(encoding='utf-8'))
            if d.get('freigegeben') is True and d.get('slug') and d.get('video_id'):
                if lang == 'en':
                    u = en.get(d['slug'])
                    if not u:
                        continue
                    d = dict(d, titel=u['titel'], rolle=u.get('rolle', d.get('rolle', '')),
                             learning=u.get('learning', d.get('learning', '')))
                liste.append(d)
    return liste


def karte(d, n, pre, lang='de'):
    t = T[lang]
    titel = esc(d['titel'])
    aria = t['laden_aria'].format(t=titel)
    gast = d.get('gast', '')
    rolle = d.get('rolle', '')
    name = esc(gast)
    if d.get('website'):
        name = f'<a href="{esc(d["website"])}" target="_blank" rel="noopener">{name}</a>'
    gast_zeile = name + (f' · {esc(rolle)}' if rolle else '')
    yt = f'https://www.youtube.com/watch?v={esc(d["video_id"])}'
    if d.get('folge_slug') and d.get('folge_nummer'):
        folge = (f'<a class="impuls-btn impuls-btn--gestrichelt" href="{pre}folgen/{esc(d["folge_slug"])}/">'
                 f'{t["folge"]}</a>')
    else:
        hinweis = esc(d.get('folge_hinweis', t['folgt'])) if lang == 'de' else t['folgt']
        folge = f'<span class="impuls-btn impuls-btn--aus" aria-disabled="true">{hinweis}</span>'
    cover = ''
    if d.get('cover'):
        cover = f'<img class="impuls-cover" src="{pre}{esc(d["cover"])}" alt="" width="640" height="360" loading="lazy">'
    klasse = 'impuls-note' + (' impuls-note--pink' if n % 3 == 1 else '')
    q1, q2 = t['q']
    lern = esc(d.get('learning', ''))
    zitat = f'<p class="impuls-g">{t["zitat"]}</p>' if t['zitat'] else ''
    return f'''    <li class="{klasse}">
      <span class="impuls-tape" aria-hidden="true"></span>
      <div class="impuls-video" data-impuls-video="{esc(d["video_id"])}" data-title="{titel}">
        {cover}
        <button type="button" class="impuls-play" data-impuls-load aria-label="{aria}">
          <span class="kreis" aria-hidden="true"></span>
          <span class="hinweis">{t["laden"]}</span>
        </button>
      </div>
      <h2 class="impuls-t">{titel}</h2>
      <p class="impuls-g">{gast_zeile}</p>
      <p class="impuls-lern">{q1}{lern}{q2}</p>
      {zitat}
      <div class="impuls-btns">
        <a class="impuls-btn" href="{yt}" target="_blank" rel="noopener">{t["mehr"]}</a>
        {folge}
      </div>
    </li>'''


TEASER_STIL = """<style>
.impuls-teaser .section-title{line-height:1.1;margin-bottom:0}
.impuls-teaser .imp-sub{font-size:18px;color:#6b6b66;margin:20px 0 32px;line-height:1.4}
.impuls-teaser .imp-liste{list-style:none;padding:0;margin:0}
.impuls-teaser .imp-liste a{display:grid;grid-template-columns:64px 1fr auto;align-items:center;gap:8px;padding:22px 0;border-bottom:1px solid #e5e5df;text-decoration:none;color:#141414}
.impuls-teaser .imp-liste a:hover .imp-t,.impuls-teaser .imp-liste a:focus-visible .imp-t{color:#E30B6E}
.impuls-teaser .imp-liste a:focus-visible{outline:3px solid #1D4ED8;outline-offset:4px}
.impuls-teaser .imp-num{font-weight:800;font-size:32px;color:#bdbab0}
.impuls-teaser .imp-t{display:block;font-size:22px;font-weight:700;letter-spacing:-.01em}
.impuls-teaser .imp-g{display:block;font-size:14px;color:#6b6b66;margin-top:4px}
.impuls-teaser .imp-arrow{font-size:22px}
.impuls-teaser .imp-liste li:last-child a{border-bottom:0}
.impuls-teaser .btn{margin-top:40px}
@media (max-width:600px){.impuls-teaser .imp-t{font-size:19px}.impuls-teaser .imp-liste a{grid-template-columns:44px 1fr}.impuls-teaser .imp-arrow{display:none}}
@media (prefers-reduced-motion:reduce){.impuls-teaser .imp-liste a{transition:none!important}}
</style>
"""


def teaser_html(pre='', lang='de'):
    """Teaser für die Startseite (Variante 3: nummerierte Liste). Leer, solange kein Impuls freigegeben ist."""
    liste = laden(lang)
    if not liste:
        return ''
    t = T[lang]
    punkte = ''.join(
        f'<li><a href="{pre}{t["pfad"]}"><span class="imp-num">{n:02d}</span>'
        f'<span><span class="imp-t">{esc(d["titel"])}</span>'
        f'<span class="imp-g">{t["mit"]} {esc(d.get("gast", ""))}</span></span>'
        f'<span class="imp-arrow" aria-hidden="true">→</span></a></li>'
        for n, d in enumerate(liste, 1))
    return f'''<section class="section impuls-teaser" aria-labelledby="impulse-h">
{TEASER_STIL}  <p class="kicker">{t["kicker"]}</p>
  <h2 id="impulse-h" class="section-title">{t["sub"]}</h2>
  <p class="imp-sub">{t["intro"]}</p>
  <ol class="imp-liste">{punkte}</ol>
  <a class="btn" href="{pre}{t["pfad"]}">{t["alle"]}</a>
</section>'''


def uebersicht(site, liste, lang='de'):
    t = T[lang]
    en = lang == 'en'
    pre = '../../' if en else '../'  # Weg zur Wurzel: en/impulse/ liegt zwei Ebenen tief
    if liste:
        karten = '\n'.join(karte(d, n, pre, lang) for n, d in enumerate(liste))
        inhalt_liste = f'<ul class="impuls-wall">\n{karten}\n</ul>'
    else:
        inhalt_liste = f'<p>{t["leer"]}</p>'
    inhalt = f'''
<main id="inhalt">
<div class="impuls-wrap">
  <h1 class="impuls-h1">{t["h1"]}</h1>
  <p class="impuls-sub">{t["sub"]}</p>
  <p class="impuls-intro">{t["intro"]}</p>
  {inhalt_liste}
</div>
</main>

'''
    canon = BASE_URL + ('en/impulse/' if en else 'impulse/')
    wechsel = '../../impulse/' if en else '../en/impulse/'
    doc = (head(t['titel'], pre, canon, FONTS + STIL, lang=lang,
                alternates=(BASE_URL + 'impulse/', BASE_URL + 'en/impulse/'))
           + header(pre, lang=lang, alt=wechsel) + inhalt + footer(pre, lang) + SKRIPT + '</body>\n</html>\n')
    ziel = site / ('en' if en else '') / 'impulse'
    ziel.mkdir(parents=True, exist_ok=True)
    (ziel / 'index.html').write_text(doc, encoding='utf-8')


def seiten(site):
    """Erzeugt docs/impulse/ und docs/en/impulse/ neu. Nicht mehr freigegebene Impulse verschwinden dabei."""
    for name in ('impulse', 'en/impulse'):
        ziel = site / name
        if ziel.exists():
            shutil.rmtree(ziel)
    uebersicht(site, laden('de'), 'de')
    uebersicht(site, laden('en'), 'en')


def urls():
    return ['impulse/', 'en/impulse/']
