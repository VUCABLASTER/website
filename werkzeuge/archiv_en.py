"""Englisches Archiv (/en/folgen/) und englische Folgenseiten (/en/folgen/<slug>/).
Nur Folgen mit Übersetzung in inhalte/folgen-en.json erscheinen. Ohne Übersetzung: keine englische Seite.
Keine Transkripte, keine Shownotes (die sind deutsch); Hinweis mit Link zur deutschen Folgenseite.
Suche und Filter nutzen dieselben data-Attribute wie das deutsche Archiv (assets/js/archiv.js)."""
import html, json, shutil
from layout import REPO, BASE_URL, head, header, footer
import plattformen

DATEI = REPO / 'inhalte' / 'folgen-en.json'
esc = lambda s: html.escape(str(s or ''), quote=True)
WERT_EN = {'optimistisch': 'optimistic', 'neugierig': 'curious', 'mutig': 'courageous',
           'authentisch': 'authentic', 'verbindend': 'connecting'}
WERTE = list(WERT_EN)
MONATE = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
datum_en = lambda d: f'{MONATE[d.month - 1]} {d.day}, {d.year}'

STIL = """<style>
.enf-wrap{max-width:1120px;margin:0 auto;padding:40px 32px 80px}
.enf-wrap h1{font-family:"Archivo",sans-serif;font-weight:900;font-size:clamp(40px,6vw,72px);line-height:1;margin:6px 0 14px}
.enf-lead{font-size:18px;max-width:62ch;line-height:1.5;margin:0 0 28px}
.enf-tools{display:flex;flex-wrap:wrap;gap:14px;align-items:end;margin:0 0 28px}
.enf-tools label{display:block;font-size:14px;font-weight:600;margin-bottom:4px}
.enf-tools input,.enf-tools select{font:inherit;padding:8px 10px;border:2px solid #161616;background:#fff;min-width:160px}
.enf-list{list-style:none;padding:0;margin:0}
.enf-item{display:grid;grid-template-columns:96px 1fr;gap:20px;padding:24px 0;border-top:1px solid #e5e5df}
.enf-item img{width:96px;height:96px;object-fit:cover}
.enf-item h2{font-family:"Archivo",sans-serif;font-size:24px;line-height:1.15;margin:4px 0 6px}
.enf-item h2 a{color:inherit}
.enf-meta,.enf-guest{font-size:15px;margin:0 0 6px;opacity:.85}
.enf-note{font-size:15px;margin:10px 0 0;opacity:.85}
.enf-btns{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}
.enf-btns a{color:#161616;border:2px solid #161616;text-decoration:none;font-weight:600;font-size:15px;padding:9px 16px}
.enf-btns a:hover{background:#161616;color:#fff}
.enf-pager{display:flex;justify-content:space-between;gap:16px;margin-top:40px;flex-wrap:wrap}
.enf-pager a{color:#161616}
.enf-learn{padding-left:22px}
.enf-learn li{margin-bottom:10px;line-height:1.45}
.enf-hint{font-size:15px;padding:14px 16px;border:2px dashed #161616;max-width:70ch}
@media (max-width:640px){.enf-item{grid-template-columns:72px 1fr}.enf-item img{width:72px;height:72px}.enf-wrap{padding:28px 20px 64px}}
</style>
"""


def _lesen():
    if not DATEI.exists():
        return {}
    daten = json.loads(DATEI.read_text(encoding='utf-8'))
    return {int(k): v for k, v in daten.items() if k.isdigit()}


def _bild(pre, nr, alt, klein=True):
    s = '-klein' if klein else ''
    px = 240 if klein else 600
    return (f'<picture><source srcset="{pre}assets/folgen/{nr}{s}.webp" type="image/webp">'
            f'<img src="{pre}assets/folgen/{nr}{s}.jpg" alt="{esc(alt)}" width="{px}" height="{px}" loading="lazy" decoding="async"></picture>')


def _werte(info):
    return ([info['hauptwert']] if info.get('hauptwert') else []) + info.get('nebenwerte', [])


def _titel(en, f):
    return en.get('titel') or f['titel']


def uebersetzt(folgen, infos, lang_daten=None):
    """Folgen mit Übersetzung, neueste zuerst."""
    en = lang_daten if lang_daten is not None else _lesen()
    return [f for f in folgen if f['nr'] in en and en[f['nr']].get('titel')]


def _eintrag(f, info, en, hat_bild, pre):
    st = en.get('staffel', '')
    st = en.get('staffel', '')
    titel = _titel(en, f)
    werte = _werte(info)
    chips = ''.join(f'<span class="value">{WERT_EN.get(w, w)}</span>' for w in werte)
    bild_html = _bild(pre, f['nr'], '') if hat_bild.get(f['nr']) else ''
    teaser = f'<p class="enf-note">{esc(en["teaser"])}</p>' if en.get('teaser') else ''
    gast = f'<p class="enf-guest">with {esc(info["gast"])}{", " + esc(en["rolle"]) if en.get("rolle") else ""}</p>' if info.get('gast') else ''
    return f'''    <li class="enf-item" data-nr="{f["nr"]}" data-werte="{" ".join(werte)}" data-staffel="{st}" data-jahr="{f["datum"].year}" data-text="{esc((titel + " " + (en.get("teaser") or "") + " " + (info.get("gast") or "")).lower())}">
      <a href="{f["slug"]}/" tabindex="-1" aria-hidden="true">{bild_html}</a>
      <div>
        <p class="enf-meta">#{f["nr"]} · {datum_en(f["datum"])}{f" · {f['minuten']} min" if f.get("minuten") else ""}</p>
        <h2><a href="{f["slug"]}/">{esc(titel)}</a></h2>
        {gast}
        {teaser}
        <p class="enf-meta">{chips}</p>
      </div>
    </li>'''


def schreiben(site, folgen, infos, hat_bild):
    """Erzeugt site/en/folgen/ und die Folgenseiten. Ohne Übersetzungen nur das leere Archiv."""
    en_daten = _lesen()
    liste = uebersetzt(folgen, infos, en_daten)
    ziel_wurzel = site / 'en' / 'folgen'
    if ziel_wurzel.exists():
        shutil.rmtree(ziel_wurzel)
    ziel_wurzel.mkdir(parents=True)

    # Archiv
    pre = '../../'
    eintraege = '\n'.join(_eintrag(f, infos[f['nr']], en_daten[f['nr']], hat_bild, pre) for f in liste)
    werte_opt = ''.join(f'<option value="{w}">{WERT_EN[w]}</option>' for w in WERTE)
    jahre = sorted({f['datum'].year for f in liste}, reverse=True)
    jahr_opt = ''.join(f'<option value="{j}">{j}</option>' for j in jahre)
    if liste:
        inhalt_liste = f'<ol class="enf-list" data-archiv-liste>\n{eintraege}\n</ol>'
    else:
        inhalt_liste = '<p class="enf-hint">No English episode pages are published yet. The full archive is available in German.</p>'
    inhalt = f'''
<main id="inhalt">
<div class="enf-wrap">
  <p class="kicker">Archive</p>
  <h1>Episodes</h1>
  <p class="enf-lead">Since 2020 we have talked with people from science, business, psychology, sport and society. Episode titles and summaries are in English. The full episode notes and transcripts are in German.</p>
  <form class="enf-tools" data-archiv-tools hidden role="search" onsubmit="return false">
    <div><label for="suche">Search</label><input id="suche" type="search" placeholder="Guest, topic …" autocomplete="off" data-filter="text"></div>
    <div><label for="f-wert">Value</label><select id="f-wert" data-filter="wert"><option value="">All</option>{werte_opt}</select></div>
    <div><label for="f-staffel">Season</label><select id="f-staffel" data-filter="staffel"><option value="">All</option><option value="mut">Courage</option><option value="optimismus">Optimism</option></select></div>
    <div><label for="f-jahr">Year</label><select id="f-jahr" data-filter="jahr"><option value="">All</option>{jahr_opt}</select></div>
    <p data-archiv-anzahl aria-live="polite">{len(liste)} episodes</p>
  </form>
  {inhalt_liste}
  <p class="enf-note">Episodes in German: <a href="../../folgen/">full archive</a></p>
</div>
</main>
'''
    extra = (f'<meta name="description" content="Episodes of the VUCA Blaster podcast in English.">\n'
             f'<script src="{pre}assets/js/archiv.js?v=1" defer></script>\n' + STIL)
    doc = (head('Episodes – VUCA Blaster', pre, BASE_URL + 'en/folgen/', extra, lang='en',
                alternates=(BASE_URL + 'folgen/', BASE_URL + 'en/folgen/'))
           + header(pre, lang='en', alt='../../folgen/') + inhalt + footer(pre, 'en') + '</body>\n</html>\n')
    (ziel_wurzel / 'index.html').write_text(doc, encoding='utf-8')

    # Folgenseiten
    for i, f in enumerate(liste):
        info = infos[f['nr']]
        en = en_daten[f['nr']]
        p = '../../../'
        titel = _titel(en, f)
        werte = ''.join(f'<li class="value{" value--main" if w == info.get("hauptwert") else ""}">{WERT_EN.get(w, w)}</li>' for w in _werte(info))
        learn = ''
        if en.get('learnings'):
            learn = ('<h2>Key learnings</h2><ol class="enf-learn">' + ''.join(f'<li>{esc(x)}</li>' for x in en['learnings'][:3]) + '</ol>')
        neuer = liste[i - 1] if i > 0 else None
        aelter = liste[i + 1] if i + 1 < len(liste) else None
        pager = '<nav class="enf-pager" aria-label="More episodes">'
        pager += (f'<a href="../{aelter["slug"]}/">← Older: #{aelter["nr"]} {esc(_titel(en_daten[aelter["nr"]], aelter))}</a>' if aelter else '<span></span>')
        pager += (f'<a href="../{neuer["slug"]}/">Newer: #{neuer["nr"]} {esc(_titel(en_daten[neuer["nr"]], neuer))} →</a>' if neuer else '<span></span>')
        pager += '</nav>'
        beschreibung = en.get('teaser') or titel
        inhalt = f'''
<main id="inhalt">
<div class="enf-wrap">
  <p class="kicker"><a href="../">← All episodes</a></p>
  <h1>{esc(titel)}</h1>
  <p class="enf-meta">#{f["nr"]} · <time datetime="{f["datum"]:%Y-%m-%d}">{datum_en(f["datum"])}</time>{f" · {f['minuten']} min" if f.get("minuten") else ""}</p>
  {f'<p class="enf-lead">{esc(en["teaser"])}</p>' if en.get("teaser") else ''}
  {f'<p class="enf-guest">with {esc(info["gast"])}{", " + esc(en["rolle"]) if en.get("rolle") else ""}</p>' if info.get("gast") else ''}
  {f'<ul class="value-list" aria-label="Values">{werte}</ul>' if werte else ''}
  <p class="enf-meta">Listen to this episode:</p>
  <div class="enf-btns">{plattformen.buttons(f)}</div>
  {learn}
  <p class="enf-hint">The show notes and transcript of this episode are only available in German. <a href="../../../folgen/{f["slug"]}/">Read the full episode page (in German)</a>.</p>
  {pager}
</div>
</main>
'''
        extra = (f'<meta name="description" content="{esc(beschreibung)}">\n'
                 f'<meta property="og:title" content="#{f["nr"]} {esc(titel)} – VUCA Blaster">\n'
                 f'<meta property="og:url" content="{BASE_URL}en/folgen/{f["slug"]}/">\n' + STIL)
        doc = (head(f'#{f["nr"]} {esc(titel)} – VUCA Blaster', p, f'{BASE_URL}en/folgen/{f["slug"]}/', extra, lang='en',
                    alternates=(f'{BASE_URL}folgen/{f["slug"]}/', f'{BASE_URL}en/folgen/{f["slug"]}/'))
               + header(p, lang='en', alt=f'../../../folgen/{f["slug"]}/') + inhalt + footer(p, 'en') + '</body>\n</html>\n')
        ziel = ziel_wurzel / f['slug']
        ziel.mkdir(parents=True, exist_ok=True)
        (ziel / 'index.html').write_text(doc, encoding='utf-8')


def urls(folgen, infos=None):
    """Adressen für die Sitemap (nur übersetzte Folgen)."""
    en = _lesen()
    out = ['en/folgen/'] if en else []
    out += [f'en/folgen/{f["slug"]}/' for f in folgen if f['nr'] in en and en[f['nr']].get('titel')]
    return out
