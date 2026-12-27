"""Englische Startseite (/en/) im deutschen Design.

Grundlage ist die bereits gebaute deutsche Startseite (site/index.html). Ihr Markup (Klassen, Stil, Skripte)
wird übernommen. Dynamische Blöcke (Player-Leiste, Hero-Notiz, aktuelle Folge, Archiv, Impulse) werden auf
Englisch neu erzeugt, feste Texte über TEXTE_EN ersetzt. Texte: inhalte/startseite-en.json.
Keine Drittanfragen beim Laden, keine Werbetests, Player wie auf der deutschen Seite erst nach Klick.
"""
import html, json, re
from pathlib import Path
from layout import REPO, BASE_URL, head, header, footer, version
import impuls

DATEI = REPO / 'inhalte' / 'startseite-en.json'
MAIN_JS = f'<script src="../assets/js/main.js?v={version("js/main.js")}" defer></script>\n'
esc = lambda s: html.escape(str(s or ''), quote=True)


def norm(s):
    """Vergleichsform eines Textknotens: ohne weiche Trennzeichen, Leerraum zusammengezogen."""
    return ' '.join(s.replace('\u00ad', '').replace('&shy;', '').split())


def textfeste(d):
    """Deutsche Festtexte (normalisiert) -> englische Fassung. Werte stammen aus startseite-en.json."""
    t, f = d['texte'], d['aktuelle_folge']
    h = t['hosts']
    return {
        'Impulse to go': 'Impulses to go',
        'Aussprache: Wuka Blaster': t['aussprache'],
        '„Die Welt ist komplex. Wir sehen darin': '“The world is complex. We see ',
        'Gestaltungsraum': 'room to shape',
        '.“': ' it.”',
        'hier reinhören!': 'listen here!',
        '72 Folgen seit 2020': t['hero_folgen'],
        'Wer spricht hier?': t['hosts_h'],
        'Host · Change Manager und Coach': h[0]['rolle'],
        h[0]['text']: h[0]['text'],
        'Manuel auf LinkedIn': h[0]['link_text'],
        'Co-Host · Innovationsmanager': h[1]['rolle'],
        'Sebastian auf LinkedIn': h[1]['link_text'],
        'Lust auf ein Gespräch?': t['kontakt_h'],
        'Für Gastanfragen und Ideen zu neuen Folgen erreichst du uns per E-Mail.': t['kontakt_text'],
        'Schreib uns': t['kontakt_btn'],
        'VUCA Blaster auf LinkedIn': t['linkedin'],
        'Was ist ein VUCA Blaster?': t['ueber_h'],
        'Über uns': 'About us',
        'Substantiv': t['ueber_wortart'],
        'Ein VUCA Blaster begegnet einer unübersichtlichen Welt mit Neugier, Mut, Optimismus und Authentizität. Surft auf dem Chaos, statt darin unterzugehen. Gestaltet Veränderung aktiv mit und bringt Menschen durch verbindende Kommunikation zusammen.': t['ueber_def'],
        'Die Welt wird schneller, komplexer und manchmal ziemlich unübersichtlich. Seit 2020 sprechen wir im VUCA BLASTER mit Menschen aus Wissenschaft, Wirtschaft, Psychologie, Sport und Gesellschaft darüber, wie wir mit Veränderung und Unsicherheit umgehen können. Es geht um Mut, Selbstwirksamkeit, Führung, Zusammenarbeit und Optimismus. Wir suchen Geschichten und konkrete Impulse, die im Arbeitsleben und darüber hinaus helfen.': t['ueber_text'],
        'Was heißt VUCA?': t['vuca_h'],
        'VUCA beschreibt die Welt, in der wir arbeiten:': t['vuca_text'].split(':** ')[0].replace('**', '') + ':',
        'Volatility (schnelle Veränderung), Uncertainty (Unsicherheit), Complexity (Komplexität), Ambiguity (Mehrdeutigkeit). Vieles lässt sich kaum planen.': t['vuca_text'].split(':** ', 1)[1],
        'Die Umdeutung zeigt, was daraus folgt:': t['umdeutung_h'] + ':',
        'Arndt Pechstein liest die Buchstaben als Antwort. Wer VUCA nur als Bedrohung sieht, bleibt im Problem. Die neuen Begriffe zeigen, worauf es ankommt.': t['umdeutung_text'],
        'Aus Problem wird Antwort: Vision, Upskilling, Collaboration, Agilität.': t['aus_problem'],
        'Vision statt Volatilität: ein Fixpunkt, wenn sich alles verändert.': t['buchstaben'][0][1],
        'Upskilling statt Unsicherheit: Potenziale entfalten.': t['buchstaben'][1][1],
        'Collaboration statt Komplexität: gemeinsam denken.': t['buchstaben'][2][1],
        'Agilität statt Ambiguität: anpassungsfähig bleiben.': t['buchstaben'][3][1],
        'Umdeutung nach Arndt Pechstein,': 'Reframing after Arndt Pechstein,',
        'Folge #15': 'episode #15 (in German)',
        'VUCA BLASTER – Die Welt ist komplex. Wir sehen darin Gestaltungsraum.': 'VUCA BLASTER – ' + t['tagline'],
        'Die Welt ist komplex. Wir sehen darin Gestaltungsraum.': t['tagline'],
        'Manuel Wyszynski beschäftigt sich als Change Manager und Coach damit, wie Menschen Veränderung gestalten und Erfüllung in ihrer Arbeit finden. Im VUCA BLASTER stellt er neugierige Fragen und verbindet Menschen und Ideen.': h[0]['text'],
        'Sebastian Oremek arbeitet an digitalen Innovationen für die Energiewende. Als Co-Host des VUCA BLASTER interessiert ihn, wie neue Ideen entstehen und Menschen Veränderungen gestalten.': h[1]['text'],
    }


ATTR_EN = {
    'Hauptnavigation': 'Main navigation',
    'Illustration einer VUCA Blasterin mit Kopfhörern und Mikrofon, daneben die Worte Mut, Neugier, Zuversicht': None,
    'Video VUCA BLASTER – Die Welt ist komplex. Wir sehen darin Gestaltungsraum. laden und abspielen': 'Load and play video: VUCA BLASTER – ',
    'Manuel Wyszynski': 'Manuel Wyszynski',
    'Sebastian Oremek': 'Sebastian Oremek',
}


def uebersetzen_text(main, d):
    t, f = d['texte'], d['aktuelle_folge']
    festes = textfeste(d)

    def knoten(m):
        roh = m.group(1)
        key = norm(roh)
        if not key:
            return m.group(0)
        if key in festes:
            neu = festes[key]
            return '>' + (neu if neu else '') + '<'
        return m.group(0)

    main = re.sub(r'>([^<>]+)<', knoten, main)
    # Attribute: alt, aria-label, mailto-Betreff
    main = re.sub(r'(alt|aria-label)="([^"]*)"', lambda m: f'{m.group(1)}="{attribut(m.group(2), t, f)}"', main)
    main = main.replace('subject=Gastanfrage%20VUCA%20Blaster', 'subject=Guest%20request%20VUCA%20Blaster')
    main = main.replace('VUCA BLASTER – Die Welt ist komplex. Wir sehen darin Gestaltungsraum.', 'VUCA BLASTER – ' + t['tagline'])
    # Pfade: die Seite liegt unter en/, daher eine Ebene höher für Dateien der Wurzel
    main = re.sub(r'(srcset|src|href)="assets/', r'\1="../assets/', main)
    main = re.sub(r'href="(datenschutz|impressum)/"', r'href="../\1/"', main)
    main = main.replace('href="folgen/"', 'href="folgen/"')
    return main


def attribut(wert, t, f):
    if wert == 'Illustration einer VUCA Blasterin mit Kopfhörern und Mikrofon, daneben die Worte Mut, Neugier, Zuversicht':
        return esc(t['motiv_alt'])
    if wert.startswith('Video VUCA BLASTER'):
        return 'Load and play video: VUCA BLASTER – ' + t['tagline']
    if wert == 'Hauptnavigation':
        return 'Main navigation'
    return wert


def ersetzen(text, name, neu):
    muster = re.compile(r'<!-- ' + name + r':START.*?<!-- ' + name + r':ENDE -->', re.S)
    if not muster.search(text):
        raise SystemExit(f'Fehler: Markierung {name} fehlt')
    return muster.sub(lambda m: neu, text, count=1)


def bloecke(d):
    """Dynamische Blöcke auf Englisch, Markup wie auf der deutschen Seite."""
    f, t = d['aktuelle_folge'], d['texte']
    nr, titel, gast = f['nr'], f['titel'], f['gast']
    mp3 = esc(f['mp3'])
    plattf = ''.join(f'<a class="btn" href="{esc(u)}" target="_blank" rel="noopener">{esc(n)}</a>' for n, u in f['plattformen'])
    werte = ''.join(f'<li class="value value--main"><span class="dot" aria-hidden="true"></span>{esc(f["wert"].split(" · ")[0])} · main value</li>' if i == 0
                    else '' for i in range(1))
    learn = ''.join(f'<li class="sticky"><span class="sticky-no" aria-hidden="true">{i + 1}</span>'
                    f'<span class="sticky-text">{esc(x)}</span></li>' for i, x in enumerate(f['learnings'][:3]))
    player = f'''<!-- PLAYER-LEISTE:START (englische Fassung, aus startseite-en.json) -->
<section class="now-bar" aria-label="Listen to the latest episode">
  <div class="now-bar-in" data-player data-src="{mp3}" data-title="#{nr} – {esc(titel)}">
    <span class="now-chip">New · #{nr}</span>
    <p class="now-title">{esc(titel)} <span>with {esc(gast)}</span></p>
    <div class="now-play">
      <button type="button" class="now-btn" data-player-load hidden><svg width="11" height="13" viewBox="0 0 10 12" aria-hidden="true" focusable="false"><path d="M0 0 L10 6 L0 12 Z"/></svg>Listen now</button>
      <a class="now-btn" data-player-fallback href="{mp3}">Listen now (MP3)</a>
      <p class="now-note" data-player-note>When you start, data is sent to podcaster.de · <a href="../datenschutz/">Privacy</a></p>
    </div>
  </div>
</section>
<!-- PLAYER-LEISTE:ENDE -->'''
    hero = f'''<!-- HERO-NOTIZ:START (englische Fassung) -->
    <a class="hero-note" href="#aktuell">
      <span class="magnet" aria-hidden="true"></span>
      <span class="n-kick">New · #{nr}</span>
      <span class="n-title">{esc(titel)}</span>
      <span class="n-guest">with {esc(gast)} →</span>
    </a>
    <!-- HERO-NOTIZ:ENDE -->'''
    aktuell = f'''<!-- AKTUELLE-FOLGE:START (englische Fassung, aus startseite-en.json) -->
<section id="aktuell" class="section current" aria-labelledby="aktuell-h">
  <div class="current-grid">
    <div class="current-main">
      <p class="ep-meta"><span class="chip">{esc(t["aktuell_kicker"])}</span><span class="muted">#{nr} · <time datetime="{esc(f["datum"])}">{esc(f["datum_anzeige"])}</time></span></p>
      <h2 id="aktuell-h" class="ep-title"><span class="sr-only">#{nr} – </span>{esc(titel)}</h2>
      <div class="guest"><div><p class="guest-name">with {esc(gast)}</p></div></div>
      <ul class="values" aria-label="Values of this episode"><li class="value value--main"><span class="dot" aria-hidden="true"></span>{esc(f["wert"])}</li></ul>
      <p class="label listen-label">{esc(t["aktuell_h"])}</p>
      <div class="btn-row">{plattf}</div>
      <p class="hint">{esc(t["aktuell_hinweis"])}</p>
      <a class="host-link" href="folgen/{esc(f["slug"])}/">Read more about episode #{nr}</a>
    </div>
    <div class="current-side">
      <div class="player" data-player data-src="{mp3}" data-title="#{nr} – {esc(titel)}">
        <h3 class="player-title">Player</h3>
        <p><span data-player-status>The player has not been loaded yet.</span> Loading it sends data to podcaster.de. More in the <a href="../datenschutz/">privacy policy</a>.</p>
        <button type="button" class="btn-outline" data-player-load hidden><svg width="10" height="12" viewBox="0 0 10 12" aria-hidden="true" focusable="false"><path d="M0 0 L10 6 L0 12 Z"/></svg>Load audio player</button>
        <a class="btn-outline" data-player-fallback href="{mp3}">{esc(t["aktuell_mp3"])}</a>
      </div>
    </div>
  </div>
  <div class="learnings">
    <h3 class="label">{esc(t["learnings_h"])}</h3>
    <ol class="stickies" role="list">{learn}</ol>
  </div>
</section>
<!-- AKTUELLE-FOLGE:ENDE -->'''
    archiv = f'''<!-- ARCHIV:START (englische Fassung) -->
<section id="archiv" class="section archive-teaser" aria-labelledby="archiv-h">
  <p class="kicker">{esc(t["archiv_kicker"])}</p>
  <h2 id="archiv-h" class="section-title">{esc(t["archiv_h"])}</h2>
  <p class="archive-teaser-text">{esc(t["archiv_text"])}</p>
  <a class="btn" href="folgen/">{esc(t["archiv_btn"])}</a>
</section>
<!-- ARCHIV:ENDE -->'''
    return player, hero, aktuell, archiv


def uebersetzen(de_html, d):
    # Der Inhaltsbereich reicht vom Ende des Kopfes bis zum Fuß: die Markierungen für Player, Hero, Impulse
    # und Archiv stehen in der deutschen Seite zwischen </header> und <main>.
    m = re.search(r'</header>(.*?)<footer class="site-foot"', de_html, re.S)
    if not m:
        raise SystemExit('Fehler: Kopf- oder Fußmarkierung in der deutschen Startseite nicht gefunden')
    main = m.group(1)
    # Verweise auf deutsche Folgenseiten im Fließtext zeigen auf die Wurzel, nicht auf en/folgen/
    main = re.sub(r'href="folgen/(\d+-)', r'href="../folgen/\1', main)
    player, hero, aktuell, archiv = bloecke(d)
    main = ersetzen(main, 'PLAYER-LEISTE', player)
    main = ersetzen(main, 'HERO-NOTIZ', hero)
    main = ersetzen(main, 'AKTUELLE-FOLGE', aktuell)
    main = ersetzen(main, 'ARCHIV', archiv)
    impuls_block = f'<!-- IMPULS:START (englisch) -->{impuls.teaser_html("../", "en")}<!-- IMPULS:ENDE -->'
    main = ersetzen(main, 'IMPULS', impuls_block)
    main = re.sub(r'<!-- WERBETEST:START.*?<!-- WERBETEST:ENDE -->', '', main, flags=re.S)
    main = re.sub(r'<p class="hero-meta">.*?</p>', f'<p class="hero-meta">{esc(d["texte"]["hero_folgen"])}</p>', main, count=1, flags=re.S)
    main = uebersetzen_text(main, d)
    return main


def schreiben(site, daten=DATEI):
    """Erzeugt site/en/index.html aus der fertigen deutschen Startseite (site/index.html)."""
    if not daten.exists():
        return
    d = json.loads(Path(daten).read_text(encoding='utf-8'))
    de_html = (site / 'index.html').read_text(encoding='utf-8')
    body = uebersetzen(de_html, d)
    skripte = ''.join(re.findall(r'<script>.*?</script>', de_html, re.S))
    titel = 'VUCA Blaster – Podcast on courage, change and room to shape'
    doc = (head(titel, '../', BASE_URL + 'en/', MAIN_JS, lang='en', alternates=(BASE_URL, BASE_URL + 'en/'))
           + header('../', lang='en', alt='../')
           + body + '\n' + footer('../', 'en', alt='../') + skripte + '</body>\n</html>\n')
    ziel = site / 'en'
    ziel.mkdir(parents=True, exist_ok=True)
    (ziel / 'index.html').write_text(doc, encoding='utf-8')
