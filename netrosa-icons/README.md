# Netrosa sitemap icons

One icon per parent service, industry and about page, in two sizes:

- `full/`: 160 × 160, for page openers and cards.
- `mini/`: 24 × 24, a separate, simplified drawing for 16–32px use (mega-menu links, lists).

![Contact sheet](preview.png)

## Style

Each icon follows the supplied cart/click references, in Netrosa colours:

- **3D objects:** the object faces the viewer, with depth running up-right. Top faces are outlined; right-hand faces are solid.
- **Corners:** square, matching the brand's `--radius-*: 0`.
- **Accent:** one hand-drawn gesture per icon, in Netrosa pink `#db2777`.

## Using them on the site

Paste the SVG inline and give it the site's `icon` class:

```html
<svg class="icon" ...>…</svg>
```

- The body is `currentColor`, so it follows the text colour (ink on light sections, white on dark).
- The pink accent is `class="ia"`. The existing rule `.icon .ia { fill: var(--icon-accent, var(--color-brand)) }` switches it to `--color-brand-on-dark` on dark sections, the hero and the footer.
- Faces are transparent, never white, so the icons sit on any background.

As an `<img>`, the body renders black and the accent stays `#db2777`.

## Pages

The sitemap (`localhost:3000/sitemap.xml`) was not reachable when these were made. **Pages marked "inferred" are educated guesses.** Rename or swap them once the real sitemap is checked.

| Icon | Group | Source |
|---|---|---|
| web-development | service | Netrosa's core services |
| crm-implementation | service | Netrosa's core services |
| custom-applications | service | Netrosa's core services |
| digital-marketing | service | Netrosa's core services |
| it-support | service | inferred from support / M365 work |
| renewable-energy | industry | inferred from client work |
| healthcare | industry | inferred from client work |
| trades-field-services | industry | inferred from client work and Zoho FSM |
| insurance | industry | inferred from the Insurance Me Advisory arm |
| about-us | about | inferred |
| our-team | about | inferred |
| our-process | about | inferred |
| contact | about | inferred |

`icons.json` lists the same slugs with their group and title.

## Changing or adding icons

Each icon is a small function in `src/icons.py`. It draws the icon once on a 160 grid, with separate parameters for the mini where needed. `src/engine.py` does the rest: visible faces, lit and shaded faces, overlapping objects, the marker strokes, and fitting everything to the canvas.

```bash
pip install shapely
```

```bash
cd netrosa-icons/src && python3 icons.py ../../tmp/netrosa-icons
```

```bash
npx svgo -f tmp/netrosa-icons/full -o netrosa-icons/full --multipass --precision 1
```

```bash
npx svgo -f tmp/netrosa-icons/mini -o netrosa-icons/mini --multipass --precision 2
```

```bash
python3 skills/scripts/validate_icon.py netrosa-icons/full/*.svg --require-matching-canvas
```

```bash
python3 skills/scripts/validate_icon.py netrosa-icons/mini/*.svg --require-matching-canvas
```

Run the commands from the repository root (the second one changes into `src/` itself). Pass slugs after the output folder to rebuild only some icons, for example `python3 icons.py ../../tmp/netrosa-icons contact`.
