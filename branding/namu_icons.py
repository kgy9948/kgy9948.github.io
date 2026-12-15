"""NAMU.LABS unified app icon generator.

Design rules (apply to every current and future app):
  * Grid: Android adaptive 108x108. Visible tile = 18..90 (72 units), corner radius 16.
  * Tile: diagonal gradient of the app's brand colour (top-left light -> bottom-right dark).
  * Glyph: white, stroke width 6, round caps/joins, fits roughly 34..76.
  * Exactly ONE solid (filled) element per glyph: the "now" dot.
  * Android: adaptive icon (bg + fg) + monochrome layer for themed (dark/light) icons.

Add a new app: add an entry to APPS, run `python namu_icons.py`, copy outputs from out/<app>/.
Needs: Pillow, and Chrome or Edge (headless) for SVG -> PNG.
"""
import os, shutil, subprocess, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SW = 6  # stroke width
GS = 0.88  # glyph scale around centre (54,54)


def circle(cx, cy, r):
    return f"M{cx - r},{cy}a{r},{r} 0 1,0 {2 * r},0a{r},{r} 0 1,0 {-2 * r},0z"


def rrect(x, y, w, h, r):
    return (f"M{x + r},{y}h{w - 2 * r}a{r},{r} 0 0,1 {r},{r}v{h - 2 * r}a{r},{r} 0 0,1 {-r},{r}"
            f"h{-(w - 2 * r)}a{r},{r} 0 0,1 {-r},{-r}v{-(h - 2 * r)}a{r},{r} 0 0,1 {r},{-r}z")


S, F = "stroke", "fill"
APPS = {
    # name: (gradient top-left, gradient bottom-right, [(kind, pathData), ...])
    "ReNow": ("#FF5A4E", "#D61F2C", [  # replay arrow around a record dot
        (S, "M54,36A18,18 0 1,1 38.41,45"),
        (S, "M60,30L53.5,36L60,42"),
        (F, circle(54, 54, 7)),
    ]),
    "DeckNow": ("#9A8BFF", "#5E47E6", [  # 2x2 deck keys, one lit
        (S, rrect(35, 35, 15, 15, 4)),
        (F, rrect(55, 32, 21, 21, 6.5)),
        (S, rrect(35, 58, 15, 15, 4)),
        (S, rrect(58, 58, 15, 15, 4)),
    ]),
    "RealCam": ("#FF7A3D", "#E04A0A", [  # camera body + solid lens
        (S, "M33,49a7,7 0 0,1 7,-7h4.5l3,-6h13l3,6h4.5a7,7 0 0,1 7,7v16a7,7 0 0,1 -7,7h-28a7,7 0 0,1 -7,-7z"),
        (F, circle(54, 57, 7.5)),
    ]),
    "ClaNotiNow": ("#4CC882", "#1E8A4E", [  # bell + notification dot
        (S, "M39,68c3,-3 4,-6 4,-11v-4a11,11 0 0,1 22,0v4c0,5 1,8 4,11"),
        (S, "M37,68H71"),
        (S, "M50,75H58"),
        (F, circle(71.5, 36.5, 6.5)),
    ]),
    "LauncherNow": ("#566079", "#1F2433", [  # rocket + window dot (hub of the Now series)
        (S, "M54,31c8,6 12,16 10,30h-20c-2,-14 2,-24 10,-30z"),
        (S, "M44,54l-7,10h8"),
        (S, "M64,54l7,10h-8"),
        (S, "M50,69l4,7l4,-7"),
        (F, circle(54, 45, 5)),
    ]),
    "StoraNow": ("#FFB52E", "#E07400", [  # storage cylinder + free-space dot
        (S, "M35,40a19,6.5 0 1,0 38,0a19,6.5 0 1,0 -38,0"),
        (S, "M35,40v27a19,6.5 0 0,0 38,0v-27"),
        (S, "M35,53.5a19,6.5 0 0,0 38,0"),
        (F, circle(63, 66, 3)),
    ]),
    "MemNow": ("#E064E0", "#9A2BB5", [  # RAM stick + one chip
        (S, rrect(31, 39, 46, 24, 4)),
        (S, "M40,63v8"),
        (S, "M51,63v8"),
        (S, "M68,63v8"),
        (F, rrect(39, 46, 13, 10, 2.5)),
    ]),
    "QSetNow": ("#2FD1B8", "#0B8A80", [  # window + quick bolt
        (S, rrect(32, 34, 44, 40, 7)),
        (S, "M32,45H76"),
        (F, "M57,49L46,62h8l-3,10l12,-14h-8z"),
    ]),
    "ZipNow": ("#FF6390", "#D0265A", [  # box + zipper pull
        (S, rrect(33, 33, 42, 42, 8)),
        (S, "M54,33v7"),
        (S, "M54,46v4"),
        (F, rrect(48.5, 55, 11, 14, 3.5)),
    ]),
    "ServerNow": ("#6F83B8", "#2F3E6E", [  # two rack units + status LED
        (S, rrect(33, 33, 42, 18, 5)),
        (S, rrect(33, 57, 42, 18, 5)),
        (S, "M41,42h10"),
        (S, "M41,66h10"),
        (F, circle(65, 42, 3.8)),
    ]),
    "RemoteNow": ("#4AA3FF", "#1D5FD6", [  # remote display + pointer + connection dot
        (S, rrect(32, 35, 44, 31, 5)),
        (S, "M54,66v8M45,74h18"),
        (S, "M43,47l8,5l-8,5"),
        (F, circle(64, 51, 4)),
    ]),
    "AlarmNow": ("#FFC23D", "#E58A00", [  # alarm clock: face + hands + two bells + legs, solid centre dot
        (S, circle(54, 57, 17)),
        (S, "M54,46v11l7,4"),
        (S, "M33,41a9,9 0 0,1 10,-9"),
        (S, "M75,41a9,9 0 0,0 -10,-9"),
        (S, "M43,72l-4,5M65,72l4,5"),
        (F, circle(54, 57, 3.8)),
    ]),
    "NetNow": ("#9AD23A", "#4E8A12", [  # firewall shield + network link, solid node
        (S, "M54,31l18,7v13c0,12 -8,21 -18,25c-10,-4 -18,-13 -18,-25v-13z"),
        (S, "M44,64l10,-10l10,10"),
        (F, circle(54, 51, 4.6)),
    ]),
    "ControlNow": ("#B47BFF", "#7A2FE0", [  # gamepad + d-pad, one solid face button
        (S, "M39,41h30c6,0 9.5,4 10.5,9.5l3,14c1,5.5 -5,8.5 -9.5,4l-6,-6h-26l-6,6c-4.5,4.5 -10.5,1.5 -9.5,-4l3,-14c1,-5.5 4.5,-9.5 10.5,-9.5z"),
        (S, "M42,51v9M37.5,55.5h9"),
        (F, circle(67, 55.5, 4.2)),
    ]),
    "NoVRC": ("#FF6B6B", "#C9243A", [  # VR headset crossed out
        (S, "M36,44h36c3.5,0 6,2.5 6,6v11c0,3.5 -2.5,6 -6,6h-11l-4.5,-5.5h-5l-4.5,5.5h-11c-3.5,0 -6,-2.5 -6,-6v-11c0,-3.5 2.5,-6 6,-6z"),
        (S, "M33,33L75,75"),
    ]),
    "ClientNow": ("#38BBFF", "#1173D0", [  # laptop + download arrow
        (S, rrect(37, 35, 34, 26, 4)),
        (S, "M30,70H78"),
        (S, "M54,41v8"),
        (F, "M54,56l-7,-7h14z"),
    ]),
}


def svg(name, size=None):
    c1, c2, parts = APPS[name]
    wh = f' width="{size}" height="{size}"' if size else ""
    body = []
    for kind, d in parts:
        if kind == S:
            body.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{SW}" '
                        'stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            body.append(f'<path d="{d}" fill="#fff"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="18 18 72 72"{wh}>'
            f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="18" y1="18" x2="90" y2="90">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'<rect x="18" y="18" width="72" height="72" rx="16" fill="url(#g)"/><g transform="translate(54 54) scale({GS}) translate(-54 -54)">{"".join(body)}</g></svg>')


def android_bg(name):
    c1, c2, _ = APPS[name]
    return f'''<?xml version="1.0" encoding="utf-8"?>
<!-- {name} launcher background (generated by NowProject/branding/namu_icons.py) -->
<vector xmlns:android="http://schemas.android.com/apk/res/android" xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M0,0h108v108h-108z">
        <aapt:attr name="android:fillColor">
            <gradient android:type="linear" android:startX="18" android:startY="18" android:endX="90" android:endY="90"
                android:startColor="{c1}" android:endColor="{c2}" />
        </aapt:attr>
    </path>
</vector>
'''


def android_fg(name):
    _, _, parts = APPS[name]
    lines = []
    for kind, d in parts:
        if kind == S:
            lines.append(f'    <path android:pathData="{d}" android:strokeColor="#FFFFFF" android:strokeWidth="{SW}"\n'
                         '        android:strokeLineCap="round" android:strokeLineJoin="round" />')
        else:
            lines.append(f'    <path android:pathData="{d}" android:fillColor="#FFFFFF" />')
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<!-- {name} launcher glyph (generated by NowProject/branding/namu_icons.py) -->\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
            f'  <group android:pivotX="54" android:pivotY="54" android:scaleX="{GS}" android:scaleY="{GS}">\n'
            + "\n".join(lines) + "\n  </group>\n</vector>\n")


ADAPTIVE = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_bg" />
    <foreground android:drawable="@drawable/ic_launcher_fg" />
    <monochrome android:drawable="@drawable/ic_launcher_fg" />
</adaptive-icon>
'''


def browser():
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              shutil.which("chrome") or "", shutil.which("msedge") or ""):
        if p and os.path.exists(p):
            return p
    raise SystemExit("Chrome/Edge not found")


def render(name, path, size=1024):
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "i.html")
        with open(src, "w", encoding="utf-8") as f:
            f.write('<html><body style="margin:0;background:transparent">' + svg(name, size) + "</body></html>")
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--user-data-dir={os.path.join(td, 'p')}", f"--screenshot={path}",
                        f"--window-size={size},{size}", "--default-background-color=00000000", src],
                       check=True, capture_output=True, timeout=60)


def main():
    for name in APPS:
        d = os.path.join(OUT, name)
        os.makedirs(os.path.join(d, "android"), exist_ok=True)
        with open(os.path.join(d, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(svg(name))
        for fn, txt in (("ic_launcher_bg.xml", android_bg(name)), ("ic_launcher_fg.xml", android_fg(name)),
                        ("ic_launcher.xml", ADAPTIVE)):
            with open(os.path.join(d, "android", fn), "w", encoding="utf-8", newline="\n") as f:
                f.write(txt)
        big = os.path.join(d, f"{name}_1024.png")
        render(name, big)
        im = Image.open(big).convert("RGBA")
        for s in (512, 256, 192, 112):
            im.resize((s, s), Image.LANCZOS).save(os.path.join(d, f"{name}_{s}.png"), optimize=True)
        im.save(os.path.join(d, f"{name}.ico"),
                sizes=[(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (128, 128), (256, 256)])
        print("ok", name)
    # contact sheet for review
    sheet = Image.new("RGBA", (len(APPS) * 280 + 40, 600), (0, 0, 0, 0))
    for i, name in enumerate(APPS):
        ic = Image.open(os.path.join(OUT, name, f"{name}_256.png"))
        for row, bg in enumerate(((246, 247, 249, 255), (16, 18, 22, 255))):
            tile = Image.new("RGBA", (280, 300), bg)
            tile.alpha_composite(ic, (12, 22))
            sheet.paste(tile, (20 + i * 280, row * 300))
    sheet.save(os.path.join(OUT, "_sheet.png"))


if __name__ == "__main__":
    main()
