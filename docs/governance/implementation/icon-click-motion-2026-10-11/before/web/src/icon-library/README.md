# Saqr icon family · 01

Thirty approved generated drawings, preserved in one transparent RGBA atlas. The catalog is a standalone reference; existing Saqr icon placements are unchanged.

Open `/src/icon-library/index.html` on the Saqr app server. Select one of the existing three themes, Light/Dark, or Reverse colors. Select any symbol to inspect 24/32/48/64px sizes or save a self-contained transparent SVG with the current colors.

For a future approved placement, import `renderFamilyIcon` from `icons.js` and insert its inline SVG. Named symbols are listed in `iconFamily`. Main strokes inherit `--workspace-brand-ink`; accents inherit `--workspace-brand-accent`. Override `--saqr-icon-ink` and `--saqr-icon-accent` when a surface needs adjusted contrast. The catalog follows Saqr's ivory contrast treatment in dark mode and does not write personal preferences.

```js
renderFamilyIcon('suppliers', {size: 32}); // decorative next to a visible label
renderFamilyIcon('connections', {size: 24, label: 'Connections'});
```

The SVG is a viewport and color treatment of the original raster artwork, not native vector paths. The original PNG stays byte-identical. No generation or model request is needed for recoloring. `PROVENANCE.json` records the source, prompt and approval reference.
