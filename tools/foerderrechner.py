#!/usr/bin/env python3
"""Baut die Seite /foerderrechner (Förderfinder per iframe) in den Manus-Export ein.

Macht drei Dinge, idempotent:
1. Route + Seitenkomponente + SEO-Eintrag ins React-Bundle (neuer Dateiname wegen 1-Jahr-Cache)
2. Vorgerenderte Seite foerderrechner/index.html (Kopf aus /impressum, damit kein Menüpunkt aktiv ist)
3. Alle HTML-Dateien auf den neuen Bundle-Namen umstellen

Aufruf im Repo-Root: python3 tools/foerderrechner.py
"""
import hashlib, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP_URL = 'https://foerderfinder.robbe-consulting.de'
PFAD = '/foerderrechner'
TITEL = 'Förderrechner für KI & Digitalisierung | Robbe Sales & AI Consulting'
BESCHREIBUNG = ('Welche Förderung gibt es für KI-Beratung und Digitalisierung in deinem Bundesland? '
                'PLZ, Vorhaben und Betriebsgröße eingeben und passende Programme von Bund und Ländern finden.')

EYEBROW = 'Förderrechner · Bund &amp; Länder'
SUB = ('Postleitzahl, Vorhaben und Betriebsgröße eingeben – der Förderrechner zeigt dir passende Zuschüsse und Kredite '
       'von Bund und Land für KI-Beratung, Digitalisierung und Vertriebscoaching. Mit Förderhöhe, Ablauf und offiziellen Links.')
KARTEN = [
    ('BAFA-gelisteter Berater', 'Robbe Sales &amp; AI Consulting ist beim BAFA als Berater gelistet. Die Förderung von '
     'Unternehmensberatungen übernimmt je nach Region 50 bis 80 % der Beratungskosten.'),
    ('Antrag vor Auftrag', 'Bei fast allen Programmen gilt: erst den Antrag stellen, dann den Beratungsvertrag schließen. '
     'Sonst ist die Förderung weg.'),
    ('Jede Woche geprüft', 'Der Katalog wird wöchentlich mit der Förderdatenbank des Bundes und den Programmseiten '
     'abgeglichen. Gestoppte Programme erkennst du sofort.'),
]
CTA_TITEL = 'Förderung klären und Projekt starten'
CTA_TEXT = ('Du hast ein passendes Programm gefunden? Wir prüfen gemeinsam die Voraussetzungen und setzen das Projekt '
            'mit dir um.')


def js(s):  # Python-String → JS-Stringliteral (HTML-Entities aufgelöst)
    return json.dumps(html.unescape(s), ensure_ascii=False)


# ---------------------------------------------------------------- Bundle
def jsx(tag, props, kinder=None):
    p = dict(props)
    if kinder is not None:
        p['children'] = kinder
    teile = []
    for k, v in p.items():
        teile.append(f'{json.dumps(k)}:{v}')
    statisch = '!0' if isinstance(kinder, str) and kinder.startswith('[') else '!1'
    return f'i.jsxDEV({tag},{{{",".join(teile)}}},void 0,{statisch})'


def komponente():
    karten = ','.join(
        jsx('"div"', {'className': '"card-ci"'}, '[' + jsx('"h3"', {'style': '{fontSize:"20px",marginBottom:"10px"}'}, js(t)) + ','
            + jsx('"p"', {'style': '{color:"var(--ink-700)",lineHeight:1.6}'}, js(x)) + ']')
        for t, x in KARTEN)
    hero = jsx('"section"', {'className': '"hero-section"'}, jsx('"div"', {'className': '"container"', 'style': '{maxWidth:"860px"}'}, '[' + ','.join([
        jsx('"div"', {'className': '"hero-eyebrow"'}, js(EYEBROW)),
        jsx('"h1"', {'className': '"hero-title"'}, '["Welche Förderung passt zu deinem ",' + jsx('"em"', {}, '"KI-Projekt"') + ',"?"]'),
        jsx('"p"', {'className': '"hero-sub"'}, js(SUB)),
    ]) + ']'))
    rechner = jsx('"section"', {'className': '"section section-warm"', 'style': '{paddingTop:"32px"}'}, jsx('"div"', {'className': '"container"', 'style': '{maxWidth:"1100px",paddingLeft:"8px",paddingRight:"8px"}'}, '[' + ','.join([
        jsx('"iframe"', {'ref': 'r', 'src': 'FF_URL+"/?embed=1"', 'title': '"Förderrechner von Robbe Sales & AI Consulting"',
                         'loading': '"eager"', 'style': '{display:"block",width:"100%",height:"1100px",border:"0",background:"transparent"}'}),
        jsx('"p"', {'style': '{marginTop:"12px",fontSize:"13px",color:"var(--ink-500)"}'}, '["Der Rechner lädt nicht? ",' + jsx('"a"', {'href': 'FF_URL', 'target': '"_blank"', 'rel': '"noopener"', 'style': '{color:"var(--robbe-red)"}'}, '"In eigenem Fenster öffnen"') + ']'),
    ]) + ']'))
    hilfe = jsx('"section"', {'className': '"section"'}, jsx('"div"', {'className': '"container"'}, '[' + ','.join([
        jsx('"div"', {'className': '"section-header"'}, '[' + ','.join([
            jsx('"div"', {'className': '"eyebrow"', 'style': '{marginBottom:"16px"}'}, '"Fördermittel nutzen"'),
            jsx('"h2"', {'style': '{marginBottom:"8px"}'}, '"So hilft dir Robbe Sales & AI Consulting"'),
            jsx('"hr"', {'className': '"divider-accent"', 'style': '{margin:"16px 0 0"}'}),
        ]) + ']'),
        jsx('"div"', {'style': '{display:"grid",gridTemplateColumns:"repeat(auto-fit, minmax(280px, 1fr))",gap:"20px"}'}, '[' + karten + ']'),
    ]) + ']'))
    cta = jsx('"section"', {'className': '"section"'}, jsx('"div"', {'className': '"container"'}, jsx('"div"', {'className': '"cta-block-dark"'}, '[' + ','.join([
        jsx('"h2"', {'style': '{color:"var(--deck-ink)",marginBottom:"16px"}'}, js(CTA_TITEL)),
        jsx('"p"', {'style': '{color:"rgba(246,245,242,0.65)",maxWidth:"480px",margin:"0 auto 32px"}'}, js(CTA_TEXT)),
        jsx('qe', {'href': '"/kontakt"', 'className': '"btn-ci btn-ci-primary"', 'style': '{fontSize:"16px",padding:"14px 36px"}'}, '"Jetzt anfragen"'),
    ]) + ']')))
    seite = jsx('"div"', {'className': '"min-h-screen"'}, '[' + ','.join([
        jsx('mr', {'path': json.dumps(PFAD)}), jsx('fr', {}), jsx('ur', {}), hero, rechner, hilfe, cta, jsx('dr', {})]) + ']')
    return (
        # Eingebettet läuft der Förderfinder auf eigener Subdomain; lokal (Test) auf dem Dev-Server
        f'const FF_URL=typeof window!=="undefined"&&/^(localhost|127\\.0\\.0\\.1)$/.test(window.location.hostname)?"http://localhost:5190":{json.dumps(APP_URL)};'
        'function FoerderrechnerSeite(){const r=z.useRef(null);'
        'z.useEffect(()=>{const f=r.current;if(f&&f.src!==FF_URL+"/?embed=1")f.src=FF_URL+"/?embed=1";'
        'const h=e=>{if(e.origin!==FF_URL||!e.data||!r.current)return;'
        'if(e.data.typ==="foerderfinder-hoehe"&&e.data.hoehe>0)r.current.style.height=Math.ceil(e.data.hoehe)+"px";'
        'if(e.data.typ==="foerderfinder-nach-oben"){const y=r.current.getBoundingClientRect().top+window.scrollY-80;'
        'window.scrollTo({top:y,behavior:window.matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"})}};'
        'window.addEventListener("message",h);'
        # Höhe aktiv nachfragen: das iframe kann geladen sein, bevor dieser Empfänger bereitsteht
        'const frage=()=>{try{r.current&&r.current.contentWindow.postMessage({typ:"foerderfinder-hoehe-anfragen"},FF_URL)}catch(_){}};'
        'f&&f.addEventListener("load",frage);frage();const t=setTimeout(frage,1500);'
        'return()=>{window.removeEventListener("message",h);f&&f.removeEventListener("load",frage);clearTimeout(t)}},[]);'
        f'return {seite}}}'
    )


def patche_bundle():
    assets = ROOT / 'assets'
    alt = next(p for p in assets.glob('index-*.js'))
    s = alt.read_text(encoding='utf8')
    if 'function FoerderrechnerSeite(' in s:
        print('Bundle enthält die Seite schon:', alt.name)
        return alt.name, alt.name
    seo = f'{json.dumps(PFAD)}:{{title:{js(TITEL)},description:{js(BESCHREIBUNG)},path:{json.dumps(PFAD)}}},'
    for alt_txt, neu_txt in [
        ('"/ki-workflows":{title:', seo + '"/ki-workflows":{title:'),
        ('function P4(){', komponente() + 'function P4(){'),
        ('i.jsxDEV(nr,{"data-loc":"client/src/App.tsx:50",path:"/404"',
         f'i.jsxDEV(nr,{{path:{json.dumps(PFAD)},component:FoerderrechnerSeite}},void 0,!1),i.jsxDEV(nr,{{"data-loc":"client/src/App.tsx:50",path:"/404"'),
    ]:
        if s.count(alt_txt) != 1:
            raise SystemExit(f'Ankerstelle nicht eindeutig: {alt_txt[:50]} ({s.count(alt_txt)}x)')
        s = s.replace(alt_txt, neu_txt)
    tmp = assets / '_neu.js'
    tmp.write_text(patche_menue_bundle(s), encoding='utf8')
    patche_datenschutz(tmp)
    s = tmp.read_text(encoding='utf8')
    tmp.unlink()
    neu = assets / f'index-{hashlib.sha256(s.encode()).hexdigest()[:8]}.js'
    neu.write_text(s, encoding='utf8')
    alt.unlink()
    return alt.name, neu.name


# ---------------------------------------------------------------- HTML
def seite_html():
    basis = (ROOT / 'fonio' / 'index.html').read_text(encoding='utf8')
    neutral = (ROOT / 'impressum' / 'index.html').read_text(encoding='utf8')
    kopf = lambda t: t[t.find('<div id="root">'):t.find('</header>', t.find('<div id="root">')) + 9]
    s = basis.replace(kopf(basis), kopf(neutral))
    for alt, neu in [
        ('Fonio KI-Telefonagent | Robbe Sales &amp; AI Consulting', html.escape(TITEL, quote=False)),
        ('Fonio ist ein KI-Telefonagent, der Anrufe automatisch entgegennimmt, qualifiziert und weiterleitet. DSGVO-konform, auf Deutsch. Gold-Partner: Robbe Sales &amp; AI Consulting.', html.escape(BESCHREIBUNG, quote=False)),
        ('"name":"Fonio KI-Telefonagent"', '"name":"Förderrechner"'),
        ('https://robbe-consulting.de/fonio', 'https://robbe-consulting.de' + PFAD),
    ]:
        if alt not in s:
            raise SystemExit('Nicht gefunden in fonio/index.html: ' + alt[:50])
        s = s.replace(alt, neu)
    s = s.replace('<title data-rh="true"> | ' + html.escape(TITEL, quote=False), '<title data-rh="true">' + html.escape(TITEL, quote=False))
    karten = ''.join(f'<div class="card-ci"><h3 style="font-size:20px;margin-bottom:10px">{t}</h3><p style="color:var(--ink-700);line-height:1.6">{x}</p></div>' for t, x in KARTEN)
    inhalt = (
        f'<section class="hero-section"><div class="container" style="max-width:860px"><div class="hero-eyebrow">{EYEBROW}</div>'
        '<h1 class="hero-title">Welche Förderung passt zu deinem <em>KI-Projekt</em>?</h1>'
        f'<p class="hero-sub">{SUB}</p></div></section>'
        '<section class="section section-warm" style="padding-top:32px"><div class="container" style="max-width:1100px;padding-left:8px;padding-right:8px">'
        f'<iframe src="{APP_URL}/?embed=1" title="Förderrechner von Robbe Sales &amp; AI Consulting" loading="eager" style="display:block;width:100%;height:1100px;border:0;background:transparent"></iframe>'
        f'<p style="margin-top:12px;font-size:13px;color:var(--ink-500)">Der Rechner lädt nicht? <a href="{APP_URL}" target="_blank" rel="noopener" style="color:var(--robbe-red)">In eigenem Fenster öffnen</a></p>'
        '</div></section>'
        '<section class="section"><div class="container"><div class="section-header"><div class="eyebrow" style="margin-bottom:16px">Fördermittel nutzen</div>'
        '<h2 style="margin-bottom:8px">So hilft dir Robbe Sales &amp; AI Consulting</h2><hr class="divider-accent" style="margin:16px 0 0"/></div>'
        f'<div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(280px, 1fr));gap:20px">{karten}</div></div></section>'
        f'<section class="section"><div class="container"><div class="cta-block-dark"><h2 style="color:var(--deck-ink);margin-bottom:16px">{CTA_TITEL}</h2>'
        f'<p style="color:rgba(246,245,242,0.65);max-width:480px;margin:0 auto 32px">{CTA_TEXT}</p>'
        '<a style="font-size:16px;padding:14px 36px" href="/kontakt" class="btn-ci btn-ci-primary">Jetzt anfragen</a></div></div></section>'
    )
    a = s.find('</header>', s.find('<div id="root">')) + 9
    b = s.find('<footer class="site-footer">')
    s = s[:a] + inhalt + s[b:]
    ziel = ROOT / PFAD.strip('/') / 'index.html'
    ziel.parent.mkdir(exist_ok=True)
    ziel.write_text(s, encoding='utf8')
    return ziel


# ---------------------------------------------------------------- Datenschutz, Umleitung, Sitemap
DSE_ABSAETZE = [
    ('Förderrechner:', ' Auf der Seite robbe-consulting.de/foerderrechner binden wir unseren Förderrechner ein. Er läuft auf einem '
     'von uns gemieteten Server der Hostinger International Ltd. mit Serverstandort Deutschland unter '
     'foerderfinder.robbe-consulting.de; beim Aufruf werden die technisch notwendigen Verbindungsdaten verarbeitet (siehe Ziffer 4). '
     'Ihre Angaben zu Postleitzahl, Vorhaben und Betriebsgröße verwenden wir nur, um das Ergebnis zu berechnen; sie werden nicht '
     'gespeichert. Der Förderrechner setzt keine Cookies und lädt keine Dienste Dritter.'),
    ('Anfrage über den Förderrechner:', ' Wenn Sie über den Förderrechner eine Anfrage senden, verarbeiten wir Name, Unternehmen '
     '(optional), E-Mail-Adresse, Telefonnummer (optional), Ihre Nachricht sowie Ihre Angaben im Förderrechner und die angezeigten '
     'Programme. Rechtsgrundlage ist Ihre Einwilligung (Art. 6 Abs. 1 lit. a DSGVO) und Art. 6 Abs. 1 lit. b DSGVO '
     '(vorvertragliche Maßnahmen). Die Anfrage wird auf dem Server des Förderrechners gespeichert und über unsere selbst betriebene '
     'n8n-Instanz auf demselben Server weitergeleitet. Von dort wird sie per E-Mail an unser Postfach zugestellt, das wir bei '
     'Google Workspace führen (Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland); zur Verarbeitung durch '
     'Google siehe Ziffer 11. Anfragen im Förderrechner löschen wir automatisch nach 12 Monaten.'),
]
DSE_ZIFFER11 = ('Google Ireland Limited (Google Workspace) – E-Mail-Postfächer unserer Domain, in denen unter anderem Anfragen aus dem '
                'Förderrechner (Ziffer 5) eingehen. Mit Google besteht ein Vertrag zur Auftragsverarbeitung gemäß Art. 28 DSGVO. Eine '
                'Verarbeitung personenbezogener Daten in den USA ist dabei nicht ausgeschlossen; sie wird auf den Angemessenheitsbeschluss '
                'der EU-Kommission (EU-US Data Privacy Framework) gestützt, ergänzend bzw. andernfalls auf Standardvertragsklauseln gemäß '
                'Art. 46 DSGVO.')


def patche_datenschutz(bundle):
    import re
    p = ROOT / 'datenschutz' / 'index.html'
    s = p.read_text(encoding='utf8')
    if 'Förderrechner:' not in s:
        anker = '</section><section id="ki-chatbot">'
        assert s.count(anker) == 1, 'DSE-Anker (HTML) fehlt'
        neu = ''.join(f'<p><strong>{html.escape(t)}</strong>{html.escape(x, quote=False)}</p>' for t, x in DSE_ABSAETZE)
        s = s.replace(anker, neu + anker)
        anker11 = '</p><p>Im Übrigen werden Daten ausschließlich'
        assert s.count(anker11) == 1, 'DSE-Anker Ziffer 11 (HTML) fehlt'
        s = s.replace(anker11, '</p><p>' + html.escape(DSE_ZIFFER11, quote=False) + anker11)
        p.write_text(s, encoding='utf8')
    b = bundle.read_text(encoding='utf8')
    if '"Förderrechner:"' not in b:
        m = re.search(r'\]\},void 0,!0,\{fileName:"[^"]*Datenschutz\.tsx",lineNumber:97,columnNumber:\d+\},this\),i\.jsxDEV\("section",\{"data-loc":"client/src/pages/Datenschutz\.tsx:114"', b)
        assert m, 'DSE-Anker (Bundle) fehlt'
        neu = ''.join(',' + jsx('"p"', {}, '[' + jsx('"strong"', {}, js(t)) + ',' + js(x) + ']') for t, x in DSE_ABSAETZE)
        b = b[:m.start()] + neu + b[m.start():]
        anker11 = ',i.jsxDEV("p",{"data-loc":"client/src/pages/Datenschutz.tsx:165",children:"Im Übrigen'
        assert b.count(anker11) == 1, 'DSE-Anker Ziffer 11 (Bundle) fehlt'
        b = b.replace(anker11, ',' + jsx('"p"', {}, js(DSE_ZIFFER11)) + anker11)
        bundle.write_text(b, encoding='utf8')


def umleitung_und_sitemap():
    h = ROOT / '.htaccess'
    s = h.read_text(encoding='utf8')
    if 'foerderrechner' not in s:
        regel = ('  # 3b. Schreibweisen des Förderrechners -> /foerderrechner (Umlaut-URL, alter Name)\n'
                 '  RewriteRule ^(?:f\\xc3\\xb6rderrechner|f\\xc3\\xb6rderfinder|foerderfinder)/?$ /foerderrechner [R=301,L]\n\n'
                 '  # 4. /index.html')
        assert s.count('  # 4. /index.html') == 1
        h.write_text(s.replace('  # 4. /index.html', regel, 1), encoding='utf8')
    sm = ROOT / 'sitemap.xml'
    s = sm.read_text(encoding='utf8')
    if PFAD not in s:
        import datetime
        eintrag = (f'  <url>\n    <loc>https://robbe-consulting.de{PFAD}</loc>\n    <lastmod>{datetime.date.today()}</lastmod>\n'
                   '    <changefreq>weekly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>')
        sm.write_text(s.replace('</urlset>', eintrag), encoding='utf8')


# ---------------------------------------------------------------- Menü: KI-Beratung als Aufklappmenü mit Förderrechner
MENUE_ALT_DESKTOP = 'i.jsxDEV(qe,{"data-loc":"client/src/components/Header.tsx:'
def patche_menue_bundle(b):
    import re
    if 'kbItems=' in b:
        return b
    # Einträge des neuen Aufklappmenüs, direkt nach der Workflow-Liste D definiert
    anker_d = '],g=I=>({textDecoration:"none"'
    assert b.count(anker_d) == 1, 'Menü-Anker D fehlt'
    b = b.replace(anker_d, '],kbItems=[{label:f("Allgemein","Overview"),href:"/ki-beratung",desc:f("Strategie, Use Cases und Einführung","Strategy, use cases and rollout")},'
                  '{label:f("Förderrechner","Funding finder"),href:"' + PFAD + '",desc:f("Passende Förderung für dein KI-Projekt finden","Find funding for your AI project")}],'
                  'kbAktiv=["/ki-beratung","' + PFAD + '"].some(I=>n.startsWith(I)),g=I=>({textDecoration:"none"')
    # Desktop: Link „KI-Beratung“ → Aufklappmenü (gleiche Komponente wie Training/Workflows)
    m = re.search(r'i\.jsxDEV\(qe,\{"data-loc":"client/src/components/Header\.tsx:\d+",href:"/ki-beratung",style:g\(d\("/ki-beratung"\)\),children:f\("KI-Beratung","AI Consulting"\)\},void 0,!1,\{fileName:"[^"]*",lineNumber:\d+,columnNumber:\d+\},this\)', b)
    assert m, 'Desktop-Link KI-Beratung fehlt'
    b = b[:m.start()] + 'i.jsxDEV(Q0,{label:f("KI-Beratung","AI Consulting"),items:kbItems,isActive:kbAktiv},void 0,!1)' + b[m.end():]
    # Mobil: Unterpunkte ergänzen
    alt = '{label:f("KI-Beratung","AI Consulting"),href:"/ki-beratung",bold:!0},'
    assert b.count(alt) == 1, 'Mobil-Eintrag KI-Beratung fehlt'
    b = b.replace(alt, alt + '{label:f("  Allgemein","  Overview"),href:"/ki-beratung"},{label:f("  Förderrechner","  Funding finder"),href:"' + PFAD + '"},')
    return b


def patche_menue_html():
    import re
    knopf = ('<div style="position:relative"><button style="background:none;border:none;cursor:pointer;display:flex;align-items:center;gap:4px;'
             'padding:8px 10px;border-radius:var(--r-sm);font-family:var(--font-body);font-size:14px;font-weight:{w};color:{c};'
             'transition:color 0.15s;white-space:nowrap">KI-Beratung<svg width="12" height="12" viewBox="0 0 12 12" fill="none" '
             'style="transform:rotate(0deg);transition:transform 0.2s;flex-shrink:0"><path d="M2 4L6 8L10 4" stroke="currentColor" '
             'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"></path></svg></button></div>')
    muster = re.compile(r'<a style="text-decoration:none;padding:8px 10px;border-radius:var\(--r-sm\);font-family:var\(--font-body\);font-size:14px;font-weight:\d+;color:[^;]+;transition:color 0\.15s;white-space:nowrap" href="/ki-beratung">KI-Beratung</a>')
    n = 0
    for p in ROOT.rglob('*.html'):
        rel = p.relative_to(ROOT).parts[0]
        t = p.read_text(encoding='utf8')
        if not muster.search(t):
            continue
        aktiv = rel in ('ki-beratung', PFAD.strip('/'))
        t = muster.sub(knopf.format(w=600 if aktiv else 500, c='var(--robbe-red)' if aktiv else 'var(--ink-700)'), t, count=1)
        p.write_text(t, encoding='utf8'); n += 1
    return n


def main():
    alt, neu = patche_bundle()
    seite = seite_html()
    umleitung_und_sitemap()
    print('Menü in', patche_menue_html(), 'Seiten umgestellt')
    n = 0
    for p in ROOT.rglob('*.html'):
        t = p.read_text(encoding='utf8')
        if f'/assets/{alt}' in t:
            p.write_text(t.replace(f'/assets/{alt}', f'/assets/{neu}'), encoding='utf8'); n += 1
    print(f'Bundle {alt} → {neu}, {n} HTML-Dateien umgestellt, Seite: {seite.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
