# Illustrations library

Notion-style, hand-drawn black line illustrations and icons for websites, docs and decks.
Source: the free sample of the *Notion Club — Notion-Style Illustrations* community pack.
**Keep this repo private** unless the pack's licence allows redistribution.

**226 drawings · 436 SVG files**

| Set | Drawings | Styles | Size |
|---|---|---|---|
| `icons` | 194 | regular + duotone | 48 × 48 |
| `ecommerce` | 15 | regular + duotone | 600 × 500 (`buy-domain` 800 × 500) |
| `notion-club` | 5 | regular (+ duotone for woman-typing-on-laptop) | 600 × 500 |
| `office-club` | 4 | regular | 600 × 500 |
| `custom` | 1 | regular | 600 × 500 (drawn in-house in the same style) |
| `wallpapers` | 7 | as supplied (raster inside SVG) | 946 × 2048 phone / 1942 × 1000 call bg |

The pack's full catalogue sheets (incl. the 10 remaining Notion Club and 11 Office Club drawings not
supplied as separate files) are in [`catalog/`](catalog).

## Layout

```
illustrations/<set>/regular/<name>.svg
illustrations/<set>/duotone/<name>.svg   # grey (#A0A0A0) secondary strokes
illustrations/wallpapers/<name>.svg
index.json        # every drawing: name, set, kind, description, tags, size, files
previews/         # contact sheets per set
catalog/          # original catalogue sheets
scripts/          # build_index.py, split_pair.py
```

## Finding an illustration

Search `index.json` by tag or description, e.g.

```bash
python3 - <<'EOF'
import json, sys
q = "payment security".split()
items = json.load(open("index.json"))["items"]
score = lambda i: sum(2*(w in i["tags"]) + (w in i["description"].lower()) for w in q)
for i in sorted(items, key=score, reverse=True)[:5]:
    print(i["name"], i["files"]["regular"])
EOF
```

## Using on a website

- Use the SVG directly: `<img src="/illustrations/ecommerce/regular/marketing.svg" alt="Person announcing a sale with a megaphone">`.
- Club illustrations include the `#F5F5F4` background rect; delete the first `<rect>` for a transparent background.
- Icons have no background and use `stroke="black"`; inline them and swap to `currentColor` to inherit text colour.
- PNG: `rsvg-convert -w 1200 file.svg -o file.png`.

## Adding new drawings

1. Drop the SVG in `illustrations/<set>/regular/` (and `duotone/` if you have one).
2. Optionally add a description + tags in `META` in `scripts/build_index.py`.
3. Run `python3 scripts/build_index.py` and commit.

## Previews

### Ecommerce
![ecommerce](previews/ecommerce.png)

### Notion Club
![notion-club](previews/notion-club.png)

### Office Club
![office-club](previews/office-club.png)

### Icons
![icons](previews/icons.png)

### Wallpapers
![wallpapers](previews/wallpapers.png)
