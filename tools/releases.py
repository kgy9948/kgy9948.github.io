# releases.json: kgy9948 의 모든 공개 저장소 최근 릴리스 목록을 한 파일로 (GitHub Pages 로 내보냄 — API 시간당 60회 한도 없이 읽도록)
# 앱 · 사이트는 이 파일을 먼저 읽고, 없거나 오래되면 GitHub API 로.  사용: GITHUB_TOKEN=... python tools/releases.py
import re, json, os, sys, urllib.request

OWNER = 'kgy9948'
PER_REPO = 6          # 저장소마다 최근 릴리스 몇 개 (PC 앱만 새로 낸 릴리스 뒤의 APK 도 찾을 수 있게)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'releases.json')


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
    for name in sorted(repos, key=str.lower):
        rels = get(f'https://api.github.com/repos/{OWNER}/{name}/releases?per_page={PER_REPO + 4}')
        # 앱은 앞에서부터 첫 정식 릴리스를 최신으로 봄: 날짜가 아니라 버전순 (늦게 올린 폰 전용 옛 번호가 PC 최신을 가리지 않게)
        rels = sorted(rels, key=lambda r: tuple(int(x) for x in (re.findall(r'\d+', re.split(r'[-+ ]', r['tag_name'])[0]) + ['0'] * 4)[:4]), reverse=True)
        keep = []
        for r in rels:
            if r.get('draft'): continue
            keep.append({
                'tag_name': r['tag_name'], 'name': r.get('name') or '', 'html_url': r['html_url'],
                'published_at': r.get('published_at'), 'prerelease': bool(r.get('prerelease')),
                'body': (r.get('body') or '')[:4000] if not keep else '',
                'assets': [{'name': a['name'], 'size': a['size'], 'browser_download_url': a['browser_download_url'], **({'digest': a['digest']} if a.get('digest') else {})} for a in r.get('assets', [])],
            })
            if len(keep) >= PER_REPO: break
        if keep: out[name] = keep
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
