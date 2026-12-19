# Profile Asset Generators

All visual assets in `assets/` are generated deterministically using only the Python standard library and the shared pixel font in `scripts/pixel_font.py`.

## Files

- `scripts/pixel_font.py` — Exact 5×7 pixel bitmap font (`A-Z`, `0-9`, `' ! ? $ + - / . , : #`), converted to merged SVG `<path>` data with `shape-rendering="crispEdges"`, plus shared panel chrome and faint starfield helpers.
- `scripts/build_static.py` — Generates static assets and `assets/preview.html`:
  - `assets/panel-tech.svg`
  - `assets/panel-music.svg`
  - `assets/panel-connect.svg`
  - `assets/tile-linkedin.svg`, `assets/tile-discord.svg`, `assets/tile-email.svg`
  - `assets/preview.html`
  - Keeps the approved `assets/banner.svg` untouched by default (pass `--rebuild-banner` only if you want to regenerate it).
- `scripts/build_dynamic.py` — Queries the GitHub GraphQL API for `sarkar-akash` and generates:
  - `assets/panel-stats.svg`
  - `assets/panel-contributions.svg`
- `.github/workflows/profile-panels.yml` — Runs `scripts/build_dynamic.py` daily (and via manual `workflow_dispatch`) and commits updated panels as `github-actions[bot]` only when they change.

## Usage

### Build static panels, tiles, and preview page
```bash
python scripts/build_static.py
```

### Build dynamic panels with offline sample data
```bash
python scripts/build_dynamic.py --sample
```

### Build dynamic panels with live GitHub data
```bash
GH_TOKEN=your_token_here python scripts/build_dynamic.py
```

## Private Contributions Note

With the default `${{ github.token }}`, GitHub's GraphQL API only counts **public** contributions.
To make `panel-contributions.svg` and `panel-stats.svg` match your real profile graph (including **private** contributions):

1. Create a classic Personal Access Token (PAT) with the **`read:user`** scope.
2. Add it to this repository under **Settings → Secrets and variables → Actions → New repository secret** named **`GH_STATS_TOKEN`**.
3. Trigger the **Refresh Profile Panels** workflow manually once under the **Actions** tab (or wait for the daily cron).
