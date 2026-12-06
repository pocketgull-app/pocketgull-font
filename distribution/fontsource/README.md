# Fontsource Distribution for PocketGull

## Live Packages (Published via `fontsource/font-files#229`)

All four PocketGull families are live on [Fontsource](https://fontsource.org/fonts/pocketgull) and npm (closed [#168](https://github.com/fontsource/font-files/issues/168) via [PR #229](https://github.com/fontsource/font-files/pull/229)):

- `@fontsource/pocketgull` (Sans)
- `@fontsource/pocketgull-mono` (Mono)
- `@fontsource/pocketgull-slab` (Slab)
- `@fontsource/pocketgull-inline` (Inline)

> **Note:** For the full superfamily (Variable Font, Math, Serif, and multi-script subsets beyond Latin), use `npm install @pocketgull/font`.

### Developer Usage
React, Next.js, and web developers can self-host PocketGull without CDN tracking:

```bash
npm install @fontsource/pocketgull @fontsource/pocketgull-mono
# Optional display families:
npm install @fontsource/pocketgull-slab @fontsource/pocketgull-inline
```

```javascript
// In main.js / _app.js:
import "@fontsource/pocketgull/400.css"; // Fineliner
import "@fontsource/pocketgull/700.css"; // Bold Display
import "@fontsource/pocketgull-mono/400.css"; // ICU Telemetry
import "@fontsource/pocketgull-slab/700.css"; // Slab Headings
```
