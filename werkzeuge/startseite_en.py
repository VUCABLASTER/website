"""Englische Startseite (/en/). Texte und aktuelle Folge: inhalte/startseite-en.json (Entwurf, Team-Freigabe ausstehend).
Eigenständige Seite, nicht aus der deutschen Startseite abgeleitet. Keine Werbetests, kein Player, kein Drittanbieter
beim Laden. Der Impuls-Teaser kommt aus impuls.teaser_html(lang='en')."""
import html, json
from layout import REPO, BASE_URL, head, header, footer
import impuls

DATEI = REPO / 'inhalte' / 'startseite-en.json'
esc = lambda s: html.escape(str(s or ''), quote=True)


def _absatz(text):
    """Nur **fett** wird übernommen, sonst Text."""
    import re
    s = esc(text)
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)


STIL = """<style>
.en-wrap{max-width:1120px;margin:0 auto;padding:48px 32px 80px}
.en-hero h1{font-family:"Archivo",sans-serif;font-weight:900;font-size:clamp(56px,9vw,104px);line-height:.92;letter-spacing:-.03em;margin:0 0 12px}
.en-hero .tag{font-size:clamp(20px,2.4vw,28px);max-width:30ch;margin:0 0 18px;line-height:1.25}
.en-hero .aus{font-size:15px;opacity:.75;margin:0 0 20px}
.en-hero .meta{font-weight:600;margin:0 0 24px}
.en-sec{padding:56px 0;border-top:1px solid #e5e5df}
.en-sec h2{font-family:"Archivo",sans-serif;font-weight:900;font-size:clamp(32px,4.5vw,48px);line-height:1.05;margin:6px 0 16px}
.en-kicker{font-size:14px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin:0}
.en-lead{font-size:18px;max-width:62ch;line-height:1.5;margin:0 0 20px}
.en-grid{display:grid;grid-template-columns:1.1fr .9fr;gap:40px;align-items:start}
.en-learn{padding-left:22px}
.en-learn li{margin-bottom:10px;line-height:1.45}
.en-btns{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}
.en-btn{display:inline-block;text-decoration:none;color:#161616;border:2px solid #161616;font-weight:600;font-size:15px;padding:9px 16px}
.en-btn:hover{background:#161616;color:#fff}
.en-btn--dash{border-style:dashed}
.en-note{font-size:14px;opacity:.8;margin:6px 0}
.en-hosts{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:32px;list-style:none;padding:0;margin:0}
.en-hosts img{width:100%;height:auto;display:block;margin-bottom:14px}
.en-hosts h3{font-family:"Archivo",sans-serif;font-size:24px;margin:0 0 4px}
.en-hosts .r{font-weight:600;margin:0 0 10px}
.en-buchst{list-style:none;padding:0;margin:16px 0;display:grid;gap:12px}
.en-buchst li{display:grid;grid-template-columns:44px 1fr;gap:10px}
.en-buchst b{font-family:"Archivo",sans-serif;font-size:32px;line-height:1}
.en-motiv{width:100%;height:auto;margin:20px 0}
a{color:inherit}
@media (max-width:820px){.en-grid{grid-template-columns:1fr}.en-wrap{padding:32px 20px 64px}}
</style>
"""


def inhalt(lang_pre='../'):
    d = json.loads(DATEI.read_text(encoding='utf-8'))
    f, t = d['aktuelle_folge'], d['texte']
    pre = lang_pre
    plattformen = ''.join(f'<a class="en-btn" href="{esc(u)}" target="_blank" rel="noopener">{esc(n)}</a>' for n, u in f['plattformen'])
    learnings = ''.join(f'<li>{esc(x)}</li>' for x in f['learnings'])
    buchst = ''.join(f'<li><b aria-hidden="true">{esc(k)}</b><span>{esc(v)}</span></li>' for k, v in t['buchstaben'])
    hosts = ''.join(
        f'''<li><img src="{pre}assets/img/{esc(h["bild"])}" alt="{esc(h["name"])}" width="640" height="640" loading="lazy">
      <h3>{esc(h["name"])}</h3><p class="r">{esc(h["rolle"])}</p><p>{esc(h["text"])}</p>
      <p><a href="{esc(h["link"])}" target="_blank" rel="noopener">{esc(h["link_text"])}</a></p></li>'''
        for h in t['hosts'])
    impuls_teil = impuls.teaser_html(pre, 'en')
    return f'''
<main id="inhalt">
<div class="en-wrap">

<section class="en-hero" aria-labelledby="en-h1">
  <h1 id="en-h1">VUCA Blaster</h1>
  <p class="aus">{esc(t["aussprache"])}</p>
  <p class="tag">“{esc(t["tagline"])}”</p>
  <p class="meta">{esc(t["hero_folgen"])}</p>
</section>

<section class="en-sec" aria-labelledby="aktuell-h">
  <p class="en-kicker">{esc(t["aktuell_kicker"])} · #{f["nr"]} · <time datetime="{esc(f["datum"])}">{esc(f["datum_anzeige"])}</time></p>
  <div class="en-grid">
    <div>
      <h2 id="aktuell-h">{esc(f["titel"])}</h2>
      <p class="en-lead">with {esc(f["gast"])} · {esc(f["wert"])}</p>
      <p class="en-note">{esc(t["aktuell_hinweis"])}</p>
      <div class="en-btns">{plattformen}</div>
      <p><a href="{pre}folgen/{esc(f["slug"])}/">{esc(t["aktuell_folge"])}</a> · <a href="{esc(f["mp3"])}">{esc(t["aktuell_mp3"])}</a></p>
    </div>
    <div>
      <h3>{esc(t["learnings_h"])}</h3>
      <ol class="en-learn">{learnings}</ol>
    </div>
  </div>
</section>

{impuls_teil}

<section class="en-sec" aria-labelledby="archiv-h">
  <p class="en-kicker">{esc(t["archiv_kicker"])}</p>
  <h2 id="archiv-h">{esc(t["archiv_h"])}</h2>
  <p class="en-lead">{esc(t["archiv_text"])}</p>
  <a class="en-btn" href="{pre}folgen/">{esc(t["archiv_btn"])}</a>
</section>

<section id="ueber-uns" class="en-sec" aria-labelledby="ueber-h">
  <p class="en-kicker">About</p>
  <h2 id="ueber-h">{esc(t["ueber_h"])}</h2>
  <p class="en-lead"><strong>{esc(t["ueber_wort"])}</strong> · {esc(t["ueber_wortart"])}</p>
  <p class="en-lead">{esc(t["ueber_def"])}</p>
  <p class="en-lead">{esc(t["ueber_text"])}</p>
  <h3>{esc(t["vuca_h"])}</h3>
  <p class="en-lead">{_absatz(t["vuca_text"])}</p>
  <h3>{esc(t["umdeutung_h"])}</h3>
  <p class="en-lead">{esc(t["umdeutung_text"])}</p>
  <p class="en-lead">{esc(t["aus_problem"])}</p>
  <ul class="en-buchst">{buchst}</ul>
  <p class="en-note">{esc(t["umdeutung_quelle"])}: <a href="{pre}folgen/15-vuca-positiv-umdeuten-welche-strategien-koennen-dir-helfen/">#15</a></p>
  <img class="en-motiv" src="{pre}assets/img/vuca-blaster-motiv.jpg" alt="{esc(t["motiv_alt"])}" width="1200" height="800" loading="lazy">
</section>

<section class="en-sec" aria-labelledby="hosts-h">
  <p class="en-kicker">Hosts</p>
  <h2 id="hosts-h">{esc(t["hosts_h"])}</h2>
  <ul class="en-hosts">{hosts}</ul>
</section>

<section id="kontakt" class="en-sec" aria-labelledby="kontakt-h">
  <p class="en-kicker">Contact</p>
  <h2 id="kontakt-h">{esc(t["kontakt_h"])}</h2>
  <p class="en-lead">{esc(t["kontakt_text"])}</p>
  <a class="en-btn" href="mailto:hello@vucablaster.com?subject={esc(t["kontakt_betreff"]).replace(" ", "%20")}">{esc(t["kontakt_btn"])}</a>
  <p class="en-note">hello@vucablaster.com · <a href="https://www.linkedin.com/showcase/vucablaster/" target="_blank" rel="noopener">{esc(t["linkedin"])}</a></p>
</section>

</div>
</main>

'''


def schreiben(site):
    """Erzeugt site/en/index.html. Ohne inhalte/startseite-en.json passiert nichts."""
    if not DATEI.exists():
        return
    d = json.loads(DATEI.read_text(encoding='utf-8'))
    titel = 'VUCA Blaster – Podcast on uncertainty, change and room to shape'
    pre = '../'
    canon = BASE_URL + 'en/'
    doc = (head(titel, pre, canon, '', lang='en', alternates=(BASE_URL, BASE_URL + 'en/'))
           + header(pre, lang='en', alt='../')
           + inhalt(pre) + footer(pre, 'en') + '</body>\n</html>\n')
    doc = doc.replace('</head>', STIL + '</head>', 1)
    ziel = site / 'en'
    ziel.mkdir(parents=True, exist_ok=True)
    (ziel / 'index.html').write_text(doc, encoding='utf-8')
