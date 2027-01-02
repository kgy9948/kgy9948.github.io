"""Build NAMU.LABS v2 main site (index.html) and WhoAmI (whoami/index.html).

Run: python -X utf8 tools/build_main.py
Reads tools/apps.json, releases.json, and tools/main/* templates.
Preserves KIT:BOOT / KIT:CSS / KIT:CTL / KIT:JS blocks from index.html
and updates APPS, KCATS, and window.KDL cleanly.
"""
import html
import json
import pathlib
import re

R = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((R / 'tools/apps.json').read_text(encoding='utf-8'))
A = {a['name']: a for a in D['apps']}
OLD = (R / 'index.html').read_text(encoding='utf-8')
rd = lambda n: (R / 'tools/main' / n).read_text(encoding='utf-8')
bi = lambda p: f'<span lang="ko">{p[0]}</span><span lang="en">{p[1]}</span>' if p[0] != p[1] else p[0]
live = lambda z: [A[n] for n in z['apps'] if not A[n].get('soon')]

for z in D['zones']:
    for n in z['apps']:
        assert n in A, n
assert sorted(n for z in D['zones'] for n in z['apps']) == sorted(A), 'Every app must belong to exactly one zone'


def kit(m):
    a, e = (f'/*{m}*/', f'/*/{m}*/') if m.endswith('CSS') else (f'<!--{m}-->', f'<!--/{m}-->')
    return OLD[OLD.index(a):OLD.index(e) + len(e)]


REL = json.loads((R / 'releases.json').read_text(encoding='utf-8'))['repos']
NM = json.loads((R / 'tools/renames.json').read_text(encoding='utf-8')) if (R / 'tools/renames.json').exists() else {}
OLDFILE = re.compile('(?:' + '|'.join(sorted({o if isinstance(n, str) else n.get('files', o) for o, n in NM.items()} or {'-'}, key=len, reverse=True)) + r')[-.]')


def rel(repo):
    r = next((x for x in REL.get(repo, []) if not x.get('prerelease')), None)
    return r and dict(
        tag_name=r['tag_name'],
        html_url=r['html_url'],
        assets=[f for f in r['assets'] if not OLDFILE.match(f['name'])],
    )


def first(repo, pat):
    r = rel(repo)
    if not r:
        return ''
    for p in pat.split():
        rx = re.compile('^' + r'[0-9][\w.-]*?'.join(map(re.escape, p.split('*'))) + '$', re.I)
        for f in r['assets']:
            if rx.match(f['name']):
                return f['browser_download_url']
    raise SystemExit(f'No matching release asset: {repo} {pat}')


slug = lambda n: n.lower().replace(' ', '')
icon = lambda n: f'img/icons/{slug(n)}.svg'


def plat_keys(a):
    p = (a['plat'][1] + ' ' + ' '.join(a.get('links', []))).lower()
    keys = []
    for k, rx in (('windows', r'windows|\bpc\b'), ('android', r'android|phone|watch'), ('web', r'web|웹'), ('linux', r'linux'), ('minecraft', r'minecraft')):
        if re.search(rx, p):
            keys.append(k)
    return keys or ['windows']


def plat_badges(a):
    out = []
    labels = {'windows': 'Windows', 'android': 'Android', 'web': 'Web', 'linux': 'Linux', 'minecraft': 'Minecraft'}
    for k in plat_keys(a):
        if k in labels:
            out.append(labels[k])
    return out


def was_slugs(a):
    if not a.get('was'):
        return ''
    return ' '.join(re.findall(r'[a-z0-9]+', a['was'].lower()))


ZC = {'rec': '#F43F5E', 'arcade': '#F59E0B', 'fix': '#10B981', 'mix': '#3B82F6'}
FEATURED = ['NowDock', 'CutSmith', 'SwiftHaul', 'RawEye', 'PassOver']


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s)


# Build icon dock (ordered by zones)
all_live = [A[n] for z in D['zones'] for n in z['apps'] if not A[n].get('soon')]
icon_dock = '\n'.join(
    f'<a class="dock-item" role="listitem" href="#app-{slug(a["name"])}" data-name="{html.escape(a["name"])}" title="{html.escape(a["name"])}">'
    f'<img src="{icon(a["name"])}" alt="{html.escape(a["name"])}" width="44" height="44" loading="lazy"></a>'
    for a in all_live
)

# Featured spotlight bento cards
feat_html = []
for idx, name in enumerate(FEATURED):
    a = A[name]
    s = slug(name)
    r = rel(a['repo'])
    ver = r['tag_name'] if r else ''
    wide = ' wide' if idx < 2 else ''
    shot = a['shots'][0]
    p_tags = ''.join(f'<span class="plat-tag">{p}</span>' for p in plat_badges(a)[:3])
    dl = first(a['repo'], a['kdl'])
    ver_html = f'<span class="ver" data-repo="{a["repo"]}">{ver}</span>' if ver else ''
    feat_html.append(
        f'<article class="feat-card{wide}" data-open-app="{s}">'
        f'<div class="feat-media"><img src="{shot["src"]}" alt="{html.escape(shot["alt"][0])}" data-en-alt="{html.escape(shot["alt"][1])}" width="{shot["w"]}" height="{shot["h"]}" loading="lazy"></div>'
        f'<div class="feat-body">'
        f'<div class="feat-top"><img src="{icon(name)}" alt="" width="42" height="42">'
        f'<div class="feat-title"><h3>{html.escape(name)}{ver_html}</h3>'
        f'<p class="one">{bi(a["one"])}</p></div></div>'
        f'<div class="feat-foot"><div class="plat-row">{p_tags}</div>'
        f'<a class="btn p" data-repo="{a["repo"]}" data-kdl="{a["kdl"]}" href="{dl}">{bi(["다운로드", "Download"])}</a></div>'
        f'</div></article>'
    )

# Zone tabs & zone sections
zone_tabs = '\n'.join(
    f'<button type="button" class="ztab" data-zone="{z["id"]}" role="tab" aria-selected="false">'
    f'<i class="zdot" style="background:{ZC[z["id"]]}" aria-hidden="true"></i>{html.escape(z["name"])} <em class="mono">{len(live(z))}</em></button>'
    for z in D['zones']
)

zones_html = []
app_data = {}

for z in D['zones']:
    cards_html = []
    for n in z['apps']:
        a = A[n]
        if a.get('soon'):
            continue
        s = slug(n)
        r = rel(a['repo'])
        ver = r['tag_name'] if r else ''
        shot = a['shots'][0] if a.get('shots') else None
        is_portrait = bool(shot and shot['h'] > shot['w'])
        p_keys = plat_keys(a)
        p_badges = plat_badges(a)
        dl_url = '' if a.get('go') else first(a['repo'], a['kdl'])
        search_blob = ' '.join([
            n, a.get('was', ''), a['plat'][0], a['plat'][1],
            strip_tags(a['one'][0]), strip_tags(a['one'][1]),
            strip_tags(a['desc'][0]), strip_tags(a['desc'][1]),
            z['name'],
        ]).lower()

        app_data[s] = {
            'name': n,
            'repo': a['repo'],
            'site': a['site'],
            'icon': icon(n),
            'ver': ver,
            'was': a.get('was', ''),
            'one': a['one'],
            'desc': a['desc'],
            'platBadges': p_badges,
            'kdl': a['kdl'],
            'dlUrl': dl_url,
            'go': a.get('go'),
            'more': [
                ({**m, 'dlUrl': first(m['repo'], m['kdl'])} if 'repo' in m else m)
                for m in a.get('more', [])
            ],
            'shots': a.get('shots', []),
        }

        shot_html = (
            f'<div class="card-shot{" portrait" if is_portrait else ""}" data-open-app="{s}">'
            f'<img src="{shot["src"]}" alt="{html.escape(shot["alt"][0])}" data-en-alt="{html.escape(shot["alt"][1])}" width="{shot["w"]}" height="{shot["h"]}" loading="lazy"></div>'
            if shot else ''
        )
        was_val = a.get('was', '')
        was_html = f'<span class="was">{bi([f"구 {was_val}", f"was {was_val}"])}</span>' if was_val else ''
        ver_html = f'<span class="ver" data-repo="{a["repo"]}">{ver}</span>' if ver else ''
        plat_tags_html = ''.join(f'<span class="plat-tag">{p}</span>' for p in p_badges)
        if a.get('go'):
            pri_btn = f'<a class="btn p" href="{a["go"][1]}">{bi(a["go"][0])}</a>'
        else:
            pri_btn = f'<a class="btn p" data-repo="{a["repo"]}" data-kdl="{a["kdl"]}" href="{dl_url}">{bi(["다운로드", "Download"])}</a>'

        cards_html.append(
            f'<article class="card" id="app-{s}" data-slug="{s}" data-zone="{z["id"]}" '
            f'data-plats="{" ".join(p_keys)}" data-was="{was_slugs(a)}" data-search="{html.escape(search_blob)}">'
            f'{shot_html}'
            f'<div class="card-body">'
            f'<div class="card-hd" data-open-app="{s}">'
            f'<img class="card-ic" src="{icon(n)}" alt="" width="44" height="44" loading="lazy">'
            f'<div class="card-meta">'
            f'<div class="card-title-row"><h4>{html.escape(n)}</h4>'
            f'{ver_html}'
            f'{was_html}</div>'
            f'<p class="card-one">{bi(a["one"])}</p>'
            f'</div></div>'
            f'<div class="plat-row">{plat_tags_html}</div>'
            f'<div class="card-actions">{pri_btn}'
            f'<button type="button" class="btn detail" data-open-app="{s}">{bi(["자세히", "Details"])}</button>'
            f'</div></div></article>'
        )

    zones_html.append(
        f'<div class="zone-block" id="{z["id"]}" data-zone="{z["id"]}">'
        f'<div class="zone-hd"><div class="zone-hd-l">'
        f'<i class="zdot" style="background:{ZC[z["id"]]};width:9px;height:9px" aria-hidden="true"></i>'
        f'<h3>{html.escape(z["name"])}</h3><span class="zcnt mono">{len(cards_html)}</span></div>'
        f'<p>{bi(z["tag"])}</p></div>'
        f'<div class="app-grid">{"".join(cards_html)}</div></div>'
    )

# Update KIT:JS data payloads
names = [a['name'] for a in all_live]
title = ['NAMU.LABS — 필요해서 직접 만든 앱 스튜디오', 'NAMU.LABS — Apps built from need']
desc = [
    f'무료 · 오픈소스 앱 {len(names)}개 (Windows · Android · Web · Linux): ' + ', '.join(names) + '.',
    f'{len(names)} free, open-source apps for Windows, Android, Web and Linux: ' + ', '.join(names) + '.',
]
kjs = kit('KIT:JS')
APPS = [[a['name'], a['site'], a['color'], a['plat']] for a in all_live]
KC = [[z['name'], z['name'], [a['name'] for a in live(z)]] for z in D['zones']]
KDL = {
    r: rel(r)
    for r in sorted(
        {a['repo'] for a in D['apps'] if not a.get('soon')}
        | {m['repo'] for a in D['apps'] for m in a.get('more', []) if 'repo' in m}
    )
}
js_dump = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')


def sub_once(t, rx, new):
    t, n = re.subn(rx, lambda m: new, t, count=1, flags=re.S)
    assert n == 1, rx
    return t


kjs = sub_once(kjs, r'APPS=\[\[.*?\]\]\]', 'APPS=' + js_dump(APPS))
kjs = sub_once(kjs, r'KCATS=\[\[.*?\]\]\]', 'KCATS=' + js_dump(KC))
i = kjs.index('window.KDL=')
_, e = json.JSONDecoder().raw_decode(kjs[i + 11:])
kjs = kjs[:i + 11] + js_dump(KDL) + kjs[i + 11 + e:]

nav_labels = {'rec': 'Recording', 'arcade': 'Arcade', 'fix': 'PC Fix', 'mix': 'Connect'}
fill = {
    'KIT:BOOT': kit('KIT:BOOT'),
    'KIT:CSS': kit('KIT:CSS'),
    'KIT:CTL': kit('KIT:CTL'),
    'KIT:JS': kjs,
    'ICON': re.search(r'<link rel="icon"[^>]*>', OLD).group(0),
    'title_ko': title[0],
    'desc_ko': desc[0],
    'css': rd('main.css'),
    'whocss': rd('whoami.css'),
    'js': rd('main.js').strip(),
    'app_count': str(len(names)),
    'icon_dock': icon_dock,
    'featured': '\n'.join(feat_html),
    'zone_tabs': zone_tabs,
    'zones': '\n'.join(zones_html),
    'app_data_json': js_dump(app_data),
    'kit': js_dump(dict(title=title, desc=desc, tc=dict(dark='#090A0E', light='#F6F7FA'))),
    'whokit': js_dump(dict(
        title=['이 사람은 누구인가요? — NAMU.LABS', 'WhoAmI — NAMU.LABS'],
        desc=['NAMU.LABS를 만드는 kgy9948 소개와 버그 리포트 연락처 (이메일 · X · Discord).', 'Who makes NAMU.LABS, and where to send bug reports (email, X, Discord).'],
        tc=dict(dark='#090A0E', light='#F6F7FA'),
    )),
    'navlinks': ''.join(
        f'<a href="#{z["id"]}" data-jump-zone="{z["id"]}">{nav_labels[z["id"]]}</a>'
        for z in D['zones']
    ),
    'map': ''.join(
        f'<div><b>{html.escape(z["name"])}</b>' + ''.join(f'<a href="{a["site"]}">{html.escape(a["name"])}</a>' for a in live(z)) + '</div>'
        for z in D['zones']
    ),
}


def page(tpl, out, **own):
    f = {**fill, **own}
    up = f['up']
    if up:
        f['icon_dock'] = f['icon_dock'].replace('href="#', f'href="{up}#').replace('src="img/', f'src="{up}img/')
        f['navlinks'] = f['navlinks'].replace('href="#', f'href="{up}#')
    t = rd(tpl).replace('{{nav}}', rd('nav.html').strip()).replace('{{foot}}', rd('foot.html').strip())
    t = re.sub(r'\{\{bi\|(.*?)\|(.*?)\}\}', lambda m: bi([m.group(1), m.group(2)]), t, flags=re.S)
    t = re.sub(r'\{\{([\w:]+)\}\}', lambda m: f[m.group(1)], t)
    (R / out).write_text(t, encoding='utf-8', newline='\n')
    print('ok', out, len(t))


page(
    'main.html',
    'index.html',
    up='',
    home='#',
    who='whoami/',
    whocur='',
    kmenu=' data-kmenu',
    searchbtn='<button type="button" class="nav-search" id="nav-search-btn" aria-label="Search apps">'
              '<svg viewBox="0 0 20 20" fill="none"><circle cx="9" cy="9" r="5.5" stroke="currentColor" stroke-width="1.8"/><path d="m13.5 13.5 3.5 3.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
              f'<span>{bi(["검색", "Search"])}</span><kbd class="mono">/</kbd></button>',
)
page(
    'whoami.html',
    'whoami/index.html',
    up='../',
    home='../',
    who='./',
    whocur=' aria-current="page"',
    kmenu=' data-kmenu',
    searchbtn='',
)
print('apps:', len(names))
