"""메인 페이지(index.html)와 소개 페이지(whoami/index.html) 만들기:  python -X utf8 tools/build_main.py
앱 · 구역은 tools/apps.json, 모양은 tools/main/ (main.* = 메인, whoami.* = 소개, nav.html · foot.html = 두 페이지 공용).
KIT 블록(테마 · 언어 · 메뉴 · 다운로드)은 지금 index.html 것을 그대로 이어받고, 앱 목록(APPS · KCATS)과 KDL(구워 둔 릴리스)만 새로 채운다.
새 앱: zones 의 apps 에 이름을, apps 에 정보를 넣는다. 출시 전이면 "soon": true (받기 단추 없이 '준비 중' 으로만 나온다)."""
import json, re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((R / 'tools/apps.json').read_text(encoding='utf-8'))
A = {a['name']: a for a in D['apps']}
OLD = (R / 'index.html').read_text(encoding='utf-8')
rd = lambda n: (R / 'tools/main' / n).read_text(encoding='utf-8')
bi = lambda p: f'<span lang="ko">{p[0]}</span><span lang="en">{p[1]}</span>' if p[0] != p[1] else p[0]
live = lambda z: [A[n] for n in z['apps'] if not A[n].get('soon')]
for z in D['zones']:
    for n in z['apps']: assert n in A, n
assert sorted(n for z in D['zones'] for n in z['apps']) == sorted(A), '모든 앱은 한 구역에만'

def kit(m):
    a, e = (f'/*{m}*/', f'/*/{m}*/') if m.endswith('CSS') else (f'<!--{m}-->', f'<!--/{m}-->')
    return OLD[OLD.index(a):OLD.index(e) + len(e)]

REL = json.loads((R / 'releases.json').read_text(encoding='utf-8'))['repos']   # 이름을 바꾼 앱은 새 저장소 이름으로 들어 있어야 함 (releases.py 를 먼저)
NM = json.loads((R / 'tools/renames.json').read_text(encoding='utf-8')) if (R / 'tools/renames.json').exists() else {}
OLDFILE = re.compile('(?:' + '|'.join(sorted({o if isinstance(n, str) else n.get('files', o) for o, n in NM.items()} or {'-'}, key=len, reverse=True)) + r')[-.]')   # 옛 앱의 업데이트용으로 함께 올린 옛 이름 파일은 페이지에 싣지 않음
def rel(repo):
    r = next((x for x in REL.get(repo, []) if not x.get('prerelease')), None)
    return r and dict(tag_name=r['tag_name'], html_url=r['html_url'], assets=[f for f in r['assets'] if not OLDFILE.match(f['name'])])
def first(repo, pat):
    for p in pat.split():
        rx = re.compile('^' + r'[0-9][\w.-]*?'.join(map(re.escape, p.split('*'))) + '$', re.I)
        for f in rel(repo)['assets']:
            if rx.match(f['name']): return f['browser_download_url']
    raise SystemExit(f'릴리스에 맞는 파일이 없음: {repo} {pat}')

slug = lambda n: n.lower().replace(' ', '')
icon = lambda n: f'img/icons/{slug(n)}.svg'
MO = json.loads(rd('icons.json'))   # 아이콘 조각이 그대로 움직이는 그림 (_rename-kit/site/main_site.py motion 이 만듦)
def img(s, cls=''): return f'<img src="{s["src"]}" alt="{s["alt"][0]}" data-en-alt="{s["alt"][1]}" width="{s["w"]}" height="{s["h"]}" loading="lazy">'
def ver(a): return f'<span class="ver" data-repo="{a["repo"]}">{rel(a["repo"])["tag_name"]}</span>'
def head(a): return f'<h3><a href="{a["site"]}">{a["name"]}</a>{ver(a)}</h3>'
def ic(a):
    if a['name'] in MO: return f'<span class="ico mo">{MO[a["name"]]}</span>'
    return f'<span class="ico"><span class="nw-ic"><img src="{icon(a["name"])}" alt="" width="52" height="52"></span></span>'   # 움직이는 그림이 아직 없는 앱 (fx 로 icons.css 의 움직임을 씀)
def was(a): return '<span class="was">' + bi([f'(옛 이름: {a["was"]})', f'(formerly {a["was"]})']) + '</span>' if a.get('was') else ''
def text(a): return f'<p class="one">{bi(a["one"])}</p><p class="desc">{bi(a["desc"])}</p>'
def plat(a): return f'<span class="plat">{bi(a["plat"])}</span>{was(a)}'
SOON = '<span class="soon-b">' + bi(['준비 중', 'Coming soon']) + '</span>'
def btns(a):
    n = f'<span class="sr">{a["name"]} </span>'
    o = [f'<a class="btn p" data-repo="{a["repo"]}" data-kdl="{a["kdl"]}" href="{first(a["repo"], a["kdl"])}">{n}{bi(["다운로드", "Download"])}</a>',
         f'<a class="btn" href="{a["site"]}">{n}{bi(["자세히 보기", "Learn more"])}</a>']
    if a['site'].startswith('https://github.com/'): o.pop()  # 소개 사이트가 아직 없는 앱: 아래 GitHub 단추와 같은 곳이라 뺌
    if a.get('go'): o[0] = f'<a class="btn p" href="{a["go"][1]}">{n}{bi(a["go"][0])}</a>'  # 받기 대신 다른 곳으로 보내는 앱 (TINP: NowDock 으로 설치)
    for m in a.get('more', []):
        o.append(f'<a class="btn" href="{m["href"]}">{bi(m["label"])}</a>' if 'href' in m else f'<a class="btn" data-repo="{m["repo"]}" data-kdl="{m["kdl"]}" href="{first(m["repo"], m["kdl"])}">{bi(m["label"])}</a>')
    o.append(f'<a class="btn g" href="https://github.com/kgy9948/{a["repo"]}">{n}GitHub</a>')
    return '<div class="btns">' + ''.join(o) + '</div>'
def art(a, cls, inner, extra=''): return f'<article class="app {cls} {a.get("fx", "")}{" soon" if a.get("soon") else ""}" id="app-{slug(a["name"])}" style="--nc:{a["color"]}"{f' data-was="{slug(a["was"])}"' if a.get("was") else ""}{extra}>{inner}</article>'

# ── 구역별 카드 ──
SCN = {
 'CutSmith': '<svg viewBox="0 0 320 180" aria-hidden="true"><g stroke="#777" stroke-width="1"><path d="M30 40H290"/>' + ''.join(f'<path d="M{x} 40v{10 if (x-30) % 65 == 0 else 5}"/>' for x in range(30, 291, 13)) + '</g><rect x="30" y="66" width="104" height="34" rx="3" fill="#e4577a"/><g class="e-r"><rect x="138" y="66" width="86" height="34" rx="3" fill="#f0915a"/></g><rect x="56" y="108" width="150" height="24" rx="3" fill="#4a7f86"/><path d="M62 120' + ''.join(f'l3 {-7 if i % 2 else 7}' for i in range(46)) + '" fill="none" stroke="#bfe6ea"/><g class="e-head"><path d="M32 34V146" stroke="#fff" stroke-width="2"/><path d="M26 30h12l-6 9z" fill="#fff"/></g></svg>',
 'DropIn': '<svg viewBox="0 0 320 180" aria-hidden="true"><g class="d-arr"><path d="M160 40v44M142 68l18 18 18-18" fill="none" stroke="#ff7ab0" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g><rect x="70" y="122" width="180" height="8" rx="4" fill="#444"/><rect class="d-bar" x="70" y="122" width="180" height="8" rx="4" fill="#c43aa6"/><g font-family="Consolas,monospace" font-size="15" font-weight="700" fill="#fff"><text x="70" y="156">WEBM</text><text x="152" y="156">→</text><text class="d-f" x="250" y="156" text-anchor="end">MP4</text></g></svg>'}
def px(x, y, c, w=10, h=10): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
_c = ['#4aa8ff', '#e0a054', '#a9b2c3']
SCN['JustStack'] = '<svg viewBox="0 0 160 110" aria-hidden="true"><path d="M44 0V101H116V0" fill="none" stroke="#5660b8" stroke-width="2"/><g class="g-melt">' + ''.join(px(45 + i * 10, 90, _c[0]) for i in range(7)) + ''.join(px(45 + i * 10, 80, _c[0] if i < 4 else _c[1]) for i in range(7) if i != 4) + '</g>' + ''.join(px(x, 70, _c[2]) for x in (45, 55, 105)) + '<g class="g-fall">' + ''.join(px(x, y, _c[1]) for x, y in ((85, 80), (85, 70), (75, 70), (85, 60))) + '</g></svg>'
SCN['JustPin'] = '<svg viewBox="0 0 160 110" aria-hidden="true"><path d="M30 110V20L50 4h60l20 16v90" fill="none" stroke="#6a2bc4" stroke-width="4"/>' + ''.join(f'<g class="g-lamp" style="animation-delay:{i * -.33}s">{px(x, y, "#ffa63a", 12, 12)}{px(x + 4, y + 4, "#fff3c4", 4, 4)}</g>' for i, (x, y) in enumerate(((56, 26), (92, 26), (74, 46)))) + '<rect class="g-fl" x="48" y="90" width="26" height="6" fill="#ff4fa3"/><rect class="g-fr" x="86" y="90" width="26" height="6" fill="#ff4fa3"/><g class="g-ball">' + px(76, 84, '#fff', 7, 7) + '</g></svg>'
SCN['RhyMiX'] = '<svg viewBox="0 0 160 110" aria-hidden="true">' + ''.join(px(40 + i * 20, 0, '#14182f' if i % 2 else '#1c2140', 20, 110) for i in range(4)) + ''.join(f'<g class="g-n" style="--w:{-w}s">{px(42 + i * 20, 0, c, 16, 6)}</g>' for i, w, c in ((0, .2, '#c6e83a'), (1, .9, '#4fe3ff'), (2, .5, '#4fe3ff'), (3, 1.3, '#c6e83a'), (0, 1.1, '#c6e83a'), (2, 1.5, '#4fe3ff'))) + px(40, 94, '#fff', 80, 3) + '</svg>'

def rec(z):
    o = []
    for n in z['apps']:
        a = A[n]
        if n == 'Rewynd': v = img(a['shots'][0]) + '<span class="buf" aria-hidden="true">' + ''.join(f'<i style="--i:{i}"></i>' for i in range(24)) + '</span>'
        elif n == 'TapDeck': v = '<div class="tablet"><i class="tap" aria-hidden="true"></i>' + img(a['shots'][0]) + '</div>'
        elif n == 'RawEye': v = '<div class="phs">' + ''.join(f'<div class="ph">{img(s)}' + ('<i class="af" aria-hidden="true"></i><i class="flash" aria-hidden="true"></i>' if i == 1 else '') + '</div>' for i, s in enumerate(a['shots'])) + '</div>'
        elif n == 'CutSmith' and not a.get('soon'): v = '<div class="cutv">' + img(a['shots'][0]) + '<span class="half" style="--s:url(' + a['shots'][0]['src'] + ')" aria-hidden="true"></span><i class="nl" aria-hidden="true"><b>✂</b></i></div>'
        elif n == 'DropIn' and not a.get('soon'): v = '<div class="dncv">' + img(a['shots'][0]) + '<span class="dn-o" aria-hidden="true"><svg viewBox="0 0 120 86"><g class="dn-a"><path d="M44 8v18"/><path class="h" d="M44 48L30 31h28z"/></g><path class="dn-r" pathLength="1" d="M16 42v14a12 12 0 0 0 12 12h72"/><path class="dn-t" d="M90 56l12 12-12 12"/></svg><b><i>MP4</i><i>MP3</i><i>WAV</i><i>OGG</i></b></span></div>'
        else: v = SCN[n] if a.get('soon') else img(a['shots'][0])
        b = f'<h3>{n}</h3>{text(a)}{plat(a)}<div>{SOON}</div>' if a.get('soon') else ic(a) + head(a) + text(a) + plat(a) + btns(a)
        o.append(art(a, 'take', f'<div class="vf">{v}</div><div class="body">{b}</div>'))
    return '<div class="film" aria-hidden="true"></div><div class="wrap"><div class="tc" aria-hidden="true"><i></i>REC <span id="tc">00:00:00:00</span></div>' + zh(z) + '<div class="studio">' + ''.join(o) + '</div></div><div class="film" aria-hidden="true"></div>'
def arcade(z):
    o = []
    for n in z['apps']:
        a = A[n]; s = a.get('soon')
        o.append(art(a, 'cab', f'<div class="mq">{f"<h3>{n}</h3>" if s else head(a)}</div><div class="crt">{SCN[n] if s else img(a["shots"][0]) + ic(a)}</div><div class="deck" aria-hidden="true"><i class="stick"></i><b style="--c:#ff4f4f;--w:0s"></b><b style="--c:#ffd60a;--w:.12s"></b><b style="--c:#37d67a;--w:.24s"></b></div><div class="body">{text(a)}{plat(a)}{SOON if s else btns(a)}</div>'))
    return '<div class="wrap"><div class="coin" aria-hidden="true">INSERT COIN</div>' + zh(z) + '<div class="cabs">' + ''.join(o) + '</div></div>'
def fix(z):
    o = []; N = len(z['apps'])
    for i, n in enumerate(z['apps']):
        a = A[n]; f = N - i
        o.append(art(a, 'flr', f'<span class="no">{f}F</span><div class="t">{ic(a) if not a.get("soon") else ""}<div>{f"<h3>{n}</h3>" if a.get("soon") else head(a)}{text(a)}{plat(a)}</div></div><div class="shot">{img(a["shots"][0]) if a.get("shots") else ""}</div>{SOON if a.get("soon") else btns(a)}', f' data-floor="{f}"'))
    roof = '<svg class="roof" viewBox="0 0 1000 112" preserveAspectRatio="none" aria-hidden="true"><path d="M60 112V72H250V112M90 84h30v14H90zM140 84h30v14h-30zM190 84h30v14h-30zM330 112V52M318 64h24M322 78h16M840 112V8M820 112V8M820 30l20 18M840 30l-20 18M820 66l20 18M840 66l-20 18M520 14H960M830 0L560 14M830 0L950 14"/><g class="cr"><path d="M720 14V62M708 62h24v18h-24z"/></g></svg>'
    return '<div class="wrap">' + zh(z) + roof + '<div class="bldg"><div class="shaft" aria-hidden="true"><div class="car" id="car">9</div></div>' + ''.join(o) + '</div><div class="haz" aria-hidden="true"></div></div>'
ENDS = [('pc', 'PC', 'PC'), ('phone', '폰 · 태블릿', 'Phone · tablet'), ('watch', '워치', 'Watch'), ('web', '웹 브라우저', 'Web browser'), ('linux', 'Linux', 'Linux')]
def mix(z):
    o = []
    for n in z['apps']:
        a = A[n]
        o.append(art(a, 'node', f'<div class="hd">{ic(a) if not a.get("soon") else ""}<div>{f"<h3>{n}</h3>" if a.get("soon") else head(a)}{plat(a)}</div></div>' + (f'<div class="shot{" fit" if a["shots"][0]["w"] > 2 * a["shots"][0]["h"] else ""}">{img(a["shots"][0])}</div>' if a.get('shots') else '') + text(a) + (SOON if a.get('soon') else btns(a)), f' data-name="{n}" data-links="{" ".join(a.get("links", []))}"'))
    p = '<div class="patch" role="group" aria-labelledby="mixq"><p id="mixq">' + bi(['무엇과 무엇을 이을까요?', 'What do you want to connect?']) + '</p>' + ''.join(f'<button type="button" data-k="{k}" aria-pressed="false">{bi([a, b])}</button>' for k, a, b in ENDS) + '<output id="mixout" aria-live="polite"></output></div>'
    return '<i class="blob b1" aria-hidden="true"></i><i class="blob b2" aria-hidden="true"></i><div class="wrap">' + zh(z) + p + '<div class="net" id="net"><svg aria-hidden="true"></svg>' + ''.join(o) + '</div></div>'
def zh(z): return f'<div class="zh"><h2 id="h-{z["id"]}">{z["name"]}</h2><p>{bi(z["tag"])}</p></div>'
FN = dict(rec=rec, arcade=arcade, fix=fix, mix=mix)
zones = '\n'.join(f'<section class="z z-{z["id"]}" id="{z["id"]}" aria-labelledby="h-{z["id"]}">{FN[z["id"]](z)}</section>' for z in D['zones'])

# ── 첫 화면의 문 (장면) ──
import math
def blade(i):
    a = math.radians(i * 60); p = lambda r, t: f'{120 + r * math.cos(t):.1f} {110 + r * math.sin(t):.1f}'
    return f'<path d="M{p(30, a)}L{p(82, a + .9)}"/>'
SPR = ['..gg.gg..', '.ggggggg.', '..ggggg..', '....b....', '.yyyyyyy.', '.yykykyy.', '.yyyyyyy.', '..yy.yy..']
DOOR = dict(
 rec='<circle cx="120" cy="110" r="92" fill="var(--film)"/><circle cx="120" cy="110" r="82" fill="none" stroke="var(--zc)" stroke-width="3"/><g class="ap" fill="none" stroke="var(--zc)" stroke-width="3">' + ''.join(map(blade, range(6))) + '<circle cx="120" cy="110" r="30" fill="var(--zc)" fill-opacity=".9"/></g>',
 arcade='<g shape-rendering="crispEdges"><g class="hop">' + ''.join(px(75 + x * 10, 74 + y * 10, dict(g='#2fbf62', b='#c98a4b', y='#ffb35c', k='#14142b')[c]) for y, r in enumerate(SPR) for x, c in enumerate(r) if c != '.') + '</g>' + px(0, 162, 'var(--ink)', 240, 8) + ''.join(f'<g class="cn" style="--w:{i * -.3}s">{px(x, 96, "var(--zc)", 14, 20)}</g>' for i, x in enumerate((24, 46, 184, 206))) + '</g>',
 fix='<g fill="none" stroke="var(--ztx)" stroke-width="2"><path d="M60 200V40H180V200M40 200H200M74 40V24h34v16M150 40V10M150 12h34M150 26l12-14M178 12v12"/></g>' + ''.join(f'<rect class="win" style="--w:{-((i * 7) % 12) * .42:.2f}s" x="{76 + i % 3 * 34}" y="{58 + i // 3 * 34}" width="20" height="20" fill="var(--zc)"/>' for i in range(12)),
 mix='<circle class="ma" cx="86" cy="110" r="62" fill="var(--m1)"/><circle class="mb" cx="154" cy="110" r="62" fill="var(--m2)" fill-opacity=".75"/><g fill="none" stroke="var(--ztx)" stroke-width="4" stroke-linecap="round"><path d="M86 110C100 70 140 150 154 110"/></g><circle cx="86" cy="110" r="9" fill="var(--ztx)"/><circle cx="154" cy="110" r="9" fill="var(--ztx)"/>')
doors = '\n'.join(f'<div class="door z z-{z["id"]}"><svg class="sc" viewBox="0 0 240 220" aria-hidden="true">{DOOR[z["id"]]}</svg><h2><a href="#{z["id"]}">{z["name"]}</a></h2><p>{bi(z["tag"])}</p><ul>' + ''.join(f'<li><a href="#app-{slug(a["name"])}" title="{a["name"]}"><img src="{icon(a["name"])}" alt="{a["name"]}" width="34" height="34"></a></li>' for a in live(z)) + '</ul></div>' for z in D['zones'])

ZC = dict(rec='#ff5a4a', arcade='#e8b900', fix='#4d8fdd', mix='#1fb596')
names = [a['name'] for z in D['zones'] for a in live(z)]
title = ['NAMU.LABS — 필요해서 직접 만든 Now 앱', 'NAMU.LABS — Now apps built from need']
desc = ['무료 · 오픈소스 Now 앱을 네 구역에서: ' + ' · '.join(z['name'] for z in D['zones']) + '. ' + ', '.join(names) + '.', 'Free, open source Now apps in four zones: ' + ', '.join(z['name'] for z in D['zones']) + '. ' + ', '.join(names) + '.']
kjs = kit('KIT:JS')
APPS = [[a['name'], a['site'], a['color'], a['plat']] for z in D['zones'] for a in live(z)]
KC = [[z['name'], z['name'], [a['name'] for a in live(z)]] for z in D['zones']]
KDL = {r: rel(r) for r in sorted({a['repo'] for a in D['apps'] if not a.get('soon')} | {m['repo'] for a in D['apps'] for m in a.get('more', []) if 'repo' in m})}
js = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
def sub(t, rx, new):
    t, n = re.subn(rx, lambda m: new, t, count=1, flags=re.S); assert n == 1, rx; return t
kjs = sub(kjs, r'APPS=\[\[.*?\]\]\]', 'APPS=' + js(APPS)); kjs = sub(kjs, r'KCATS=\[\[.*?\]\]\]', 'KCATS=' + js(KC))
i = kjs.index('window.KDL='); _, e = json.JSONDecoder().raw_decode(kjs[i + 11:]); kjs = kjs[:i + 11] + js(KDL) + kjs[i + 11 + e:]

fill = {'KIT:BOOT': kit('KIT:BOOT'), 'KIT:CSS': kit('KIT:CSS'), 'KIT:CTL': kit('KIT:CTL'), 'KIT:JS': kjs, 'ICON': re.search(r'<link rel="icon"[^>]*>', OLD).group(0),
 'title_ko': title[0], 'desc_ko': desc[0], 'css': rd('main.css') + rd('icons.css'), 'js': rd('main.js').strip() + '\n' + rd('motion.js').strip(), 'zones': zones, 'doors': doors,
 'kit': js(dict(title=title, desc=desc, tc=dict(dark='#101113', light='#f7f7f8'))),
 'navlinks': ''.join(f'<a href="#{z["id"]}" style="--zc:{ZC[z["id"]]}">{z["name"]}</a>' for z in D['zones']),
 'map': ''.join(f'<div><b>{z["name"]}</b>' + ''.join(f'<a href="{a["site"]}">{a["name"]}</a>' for a in live(z)) + '</div>' for z in D['zones'])}
fill['fonts'] = re.search(r'<link rel="preconnect".*?galmuri\.css">', rd('main.html'), re.S).group(0)
fill['whocss'] = rd('whoami.css')
fill['whokit'] = js(dict(title=['이 사람은 누구인가요? — NAMU.LABS', 'WhoAmI — NAMU.LABS'], desc=['NAMU.LABS를 만드는 kgy9948 소개와 버그 리포트 연락처 (이메일 · X · Discord).', 'Who makes NAMU.LABS, and where to send bug reports (email, X, Discord).'], tc=dict(dark='#101113', light='#f7f7f8')))

def page(tpl, out, **own):
    """틀을 채워 쓴다. up = 메인 페이지까지의 경로 ('' 또는 '../')"""
    f = {**fill, **own}; up = f['up']
    if up: f['doors'] = f['doors'].replace('href="#', f'href="{up}#').replace('src="img/', f'src="{up}img/'); f['navlinks'] = f['navlinks'].replace('href="#', f'href="{up}#')
    t = rd(tpl).replace('{{nav}}', rd('nav.html').strip()).replace('{{foot}}', rd('foot.html').strip())
    t = re.sub(r'\{\{bi\|(.*?)\|(.*?)\}\}', lambda m: bi([m.group(1), m.group(2)]), t, flags=re.S)
    t = re.sub(r'\{\{([\w:]+)\}\}', lambda m: f[m.group(1)], t)
    (R / out).write_text(t, encoding='utf-8', newline='\n'); print('ok', out, len(t))

page('main.html', 'index.html', up='', home='#', who='whoami/', whocur='', kmenu='', replay='<button type="button" id="replay">' + bi(['셔터 다시 열기', 'Replay the opening']) + '</button>')
page('whoami.html', 'whoami/index.html', up='../', home='../', who='./', whocur=' aria-current="page"', kmenu=' data-kmenu', replay='')
print('앱', len(names), '준비 중', len(A) - len(names))
