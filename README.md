# Reality File Transfer website

Static site, Chinese at `/` and English at `/en/`. Meant for GitHub Pages in `jason-jm/reality-file-transfer`
(change `REPO` in `src/content.py` if it lives elsewhere).

```bash
python3 src/build.py .     # writes index.html, en/index.html, assets/site.css, assets/site.js
python3 src/og.py .        # share images assets/og-zh.jpg, assets/og-en.jpg (needs Google Chrome)
```

- All text: `src/content.py` (one dict per language). Version, file names and sizes are at the top.
- Download buttons point to `https://github.com/<REPO>/releases/download/v<VERSION>/<file>`, so the
  GitHub release `v<VERSION>` must carry exactly these files: the two `.dmg`, the Setup `.exe`, the
  `.zip`, the `.apk`, and `SHA256SUMS.txt`.
- On a Mac or Windows PC the main button downloads that platform's build (Intel Macs are guessed from
  the GPU name; Apple silicon is the default) and the matching card is highlighted.
- Screenshots in `assets/shots/` are real app captures: PICO windows taken from the app's own
  layer on the emulator, macOS windows from the desktop app; each in three widths (`-sm`, `-md`, full).
- `privacy.html` is a copy of `docs/privacy.html`.

For a new version: update `VERSION`, `FILES` sizes and the requirement lines in `src/content.py`,
rebuild, and publish the release with the same file names.
