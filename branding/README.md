# NAMU.LABS app icons

One icon language for every NAMU.LABS app (ReNow, DeckNow, RealCam, ClaNotiNow and all future apps).

- Tile: brand-colour diagonal gradient, 72-unit square, corner radius 16 (Android adaptive 108 grid).
- Glyph: white, stroke 6, round caps, scaled 0.88 around the centre.
- Exactly one solid element per glyph (the "now" dot).
- Android: adaptive icon + `monochrome` layer, so themed icons follow the system dark/light mode.

New app: add an entry to `APPS` in `namu_icons.py`, run `python namu_icons.py` (Pillow + Chrome/Edge), copy `out/<App>/`.
SVGs used on the site: `img/icons/`.
