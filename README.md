# NAMU.LABS

https://kgy9948.github.io/ - main page for kgy9948's Now apps, in four zones: Recording LABS, ARCADE ZONE, PC FIX BUILDING, Connect mix. Each app has its own site.

Korean / English, light / dark (follows the system by default).

## Editing the main page

`index.html` is generated. Edit the sources, then build:

- `tools/apps.json` - zones and apps (the only list; `"soon": true` = announced, not downloadable)
- `tools/main/` - template, styles and script
- `python -X utf8 tools/build_main.py` - writes `index.html`

`releases.json` is refreshed by a GitHub Actions job (`tools/releases.py`).

Made with AI (Claude Code). MIT License.
