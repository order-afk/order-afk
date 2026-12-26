# Pixel art tools

These scripts draw every picture on the profile page.

```bash
pip install pillow numpy fonttools
python3 tools/build.py
```

Give a name to draw a single one, for example `python3 tools/build.py saat-kulesi`.

| File | Draws |
|---|---|
| `px.py` | the small engine: palette, light, dithering, GIF export |
| `throne.py` | throne room |
| `rooms.py` | library, plus the walls and floors shared by the other rooms |
| `castle.py` | chapel, colosseum |
| `depths.py` | clock tower, underground caverns |
| `items.py` | inventory icons |
| `titles.py` | headings and the language switch |

## Lettering

The name, the headings and the language switch are set in Goudy Text, drawn by Frederic W. Goudy in 1928.

`fonts/goudy-text.otf` is not a commercial font file. Its outlines were traced from the alphabet on page 161 of Goudy's own book, [A Half-Century of Type Design and Typography, volume 2](https://archive.org/details/GoudyHalfCentury1946V2) (1946, public domain), and the spacing was measured from the two lines set below that alphabet. The book has no Turkish letters, so ç, ğ, ı, İ, ö, ş and ü were added using Goudy's own dots and comma, with a new breve for ğ.
