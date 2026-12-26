# Pixel art tools

These scripts draw every picture on the profile page.

```bash
pip install pillow numpy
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

The name is set in [Jacquard 24](https://fonts.google.com/specimen/Jacquard+24), under the [SIL Open Font License](fonts/OFL.txt).
