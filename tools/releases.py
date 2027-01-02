# releases.json: kgy9948 의 모든 공개 저장소 최근 릴리스 목록을 한 파일로 (GitHub Pages 로 내보냄 — API 시간당 60회 한도 없이 읽도록)
# 앱 · 사이트는 이 파일을 먼저 읽고, 없거나 오래되면 GitHub API 로.  사용: GITHUB_TOKEN=... python tools/releases.py
import re, json, os, sys, urllib.request

OWNER = 'kgy9948'
PER_REPO = 6          # 저장소마다 최근 릴리스 몇 개 (PC 앱만 새로 낸 릴리스 뒤의 APK 도 찾을 수 있게)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'releases.json')
# 이름을 바꾼 저장소: {"옛저장소": "새저장소"}, 파일 이름이 저장소 이름과 다르면 {"옛저장소": {"repo": "새저장소", "files": "옛 파일 이름 앞부분"}} (공개 앱만). 옛 버전의 앱은 releases.json 에서 옛 이름만 찾으므로 그 이름으로도 넣어 준다
RENAMES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'renames.json')


def has_old(r, prefix): return any(re.match(re.escape(prefix) + r'-\d', a['name'], re.I) for a in r['assets'])


def load_names():
    try: d = json.load(open(RENAMES, encoding='utf-8'))
    except FileNotFoundError: return {}
    return {o: (n['repo'], n.get('files', o)) if isinstance(n, dict) else (n, o) for o, n in d.items()}


def aliases(out, names):
    """옛 이름 → 새 저장소의 릴리스 가운데 옛 이름의 파일(옛이름-버전-…)이 함께 든 것만.
    새 이름의 파일만 있는 뒤 버전을 주면 옛 앱이 '설치 파일이 없습니다' 로 멈추므로, 이름을 바꾼 그 릴리스까지만 보여 준다.
    주소도 옛 저장소 이름으로 (GitHub 이 새 저장소로 넘겨줌): 관리자 권한으로 도는 옛 앱은 자기 저장소 주소만 받는다"""
    add = {}
    for old, (new, files) in names.items():
        if old in out or new not in out: continue
        rels = []
        for r in out[new]:
            if r['prerelease'] or not has_old(r, files) or len(rels) >= 3: continue
            sw = lambda u: re.sub(r'(?i)(github\.com/%s/)%s(?=/)' % (OWNER, re.escape(new)), lambda m: m.group(1) + old, u or '')
            rels.append({**r, 'html_url': sw(r['html_url']), 'assets': [{**a, 'browser_download_url': sw(a['browser_download_url'])} for a in r['assets']]})
        if rels: add[old] = rels
        else: print('no release with files named', files + '-…', 'in', new, file=sys.stderr)
    return add


def get(url):
    h = {'Accept': 'application/vnd.github+json', 'User-Agent': 'namu-labs-releases'}
    tok = os.environ.get('GITHUB_TOKEN')
    if tok: h['Authorization'] = 'Bearer ' + tok
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.load(r)


def main():
    repos, page = [], 1
    while True:
        got = get(f'https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}&type=owner')
        repos += [r['name'] for r in got if not r.get('fork') and not r.get('archived') and not r.get('private')]
        if len(got) < 100: break
        page += 1
    out = {}
    names = load_names()
    for name in sorted(repos, key=str.lower):
        rels = get(f'https://api.github.com/repos/{OWNER}/{name}/releases?per_page={100 if name in [n for n, f in names.values()] else PER_REPO + 4}')
        # 앱은 앞에서부터 첫 정식 릴리스를 최신으로 봄: 날짜가 아니라 버전순 (늦게 올린 폰 전용 옛 번호가 PC 최신을 가리지 않게)
        rels = sorted(rels, key=lambda r: tuple(int(x) for x in (re.findall(r'\d+', re.split(r'[-+ ]', r['tag_name'])[0]) + ['0'] * 4)[:4]), reverse=True)
        keep, olds = [], [f for n, f in names.values() if n == name]
        for r in rels:
            if r.get('draft'): continue
            # 최근 6개 + (이름이 바뀐 저장소면) 옛 이름의 파일이 든 가장 새 릴리스: 그 뒤로 많이 나와도 옛 버전이 업데이트할 수 있게
            # Keep the newest stable release even after a series of previews.
            need_stable = not r.get('prerelease') and not any(not k['prerelease'] for k in keep)
            if len(keep) >= PER_REPO and not need_stable and not any(has_old(r, f) and not any(has_old(k, f) for k in keep) for f in olds): continue
            keep.append({
                'tag_name': r['tag_name'], 'name': r.get('name') or '', 'html_url': r['html_url'],
                'published_at': r.get('published_at'), 'prerelease': bool(r.get('prerelease')),
                'body': (r.get('body') or '')[:4000] if not keep else '',
                'assets': [{'name': a['name'], 'size': a['size'], 'browser_download_url': a['browser_download_url'], **({'digest': a['digest']} if a.get('digest') else {}), **({'url': a['url']} if a['name'].lower().endswith('.apk') and a.get('url') else {})} for a in r.get('assets', [])],   # url(API 주소): 폰의 런처가 씀
            })
        if keep: out[name] = keep
    out.update(aliases(out, names))
    # generated: 만든 시각 (앱 · 사이트는 3시간보다 오래된 파일은 무시하고 API 로). 내용이 같으면 1시간에 한 번만 시각을 새로 써서 커밋을 줄인다
    import time
    now = int(time.time())
    try: old = json.load(open(OUT, encoding='utf-8'))
    except Exception: old = {}
    if old.get('repos') == out and now - int(old.get('generated', 0)) < 3600:
        print('unchanged'); return
    data = {'v': 1, 'owner': OWNER, 'generated': now, 'repos': out}
    text = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
    print('updated', len(out), 'repos', len(text), 'bytes')


if __name__ == '__main__':
    sys.exit(main())
