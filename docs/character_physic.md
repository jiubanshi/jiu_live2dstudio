# Nano Banana 3 Character & N-Part Live2D Decomposition

**Reading order:** `character.md` (which layers exist) → §1 master sheet → §3 per-layer generation → §4 extraction. The part table lives in `character.md` and is the single source of truth for §3 and §4; the master image is still produced first, because every layer prompt references it.

`N` is defined by `character.md`; the shipped baseline is 47 parts (`zIndex 0..46`). Nothing in this document hardcodes a part count.

## 1. Master Reference Sheet Rules
Before splitting any layer, generate or lock a single canonical **front neutral master image** (`864×1152` / `3:4` aspect ratio):
- Symmetrical front-facing A-pose or relaxed standing pose (arms slightly away from torso so sleeves never fuse into the jacket/skirt).
- Neutral calm expression: wide open eyes looking straight ahead, gentle closed smile, even flat-lit anime cel shading with clean dark-indigo/charcoal lineart.
- **Background: native transparent RGBA PNG** (see §3.1). Do not ask for a solid `#FFFFFF` or `#00FF00` background first: with Nano Banana 3 (`image-generator` / `generate_image`), a solid background prompt makes the tool save a lossy `.jpg` with no alpha, and JPEG 4:2:0 chroma subsampling smears dark lineart into dark-olive edge pixels that no chroma key fully removes.
- Use `#00FF00` chroma green only as the fallback (§3.2), for backends that return opaque RGB images. Avoid white backgrounds entirely: they cannot be keyed off white clothing or skin highlights.

## 2. Part Hierarchy — delegated to `character.md`

This document no longer carries a part table. The concrete inventory — part IDs, groups, mesh sizes, `zIndex`, and the derived `N` — lives in `character.md`, and that is the only place it is allowed to live. Read `character.md` §6 for the current table and §1–§5 for the invariants before generating anything.

**Substituting a character = replacing `character.md`.** This document is never edited for a new character; a character-specific table written here instead of there is exactly the drift `character.md` §5 is designed to catch.

What §3 and §4 depend on, and will break without:

1. **Contiguous slots** — `zIndex` covers `0..N-1`, one part per slot, no gaps or duplicates. §4 emits `rig.json` in exactly this order and composites the sanity PNG from it.
2. **Row self-consistency** — each row's interval length = its part count = its mesh count. §3 sizes one generation batch per row, and §4 crops one file per part, so a row that disagrees with itself silently drops or duplicates a layer.
3. **Fixed band order** — `character.md` §2. §3 walks the bands deepest-first when batching prompts, so a reordered band produces correct-looking parts stacked in the wrong depth order.
4. **`†` parts are never mirrored** — `character.md` §3. §4 asserts their mirror twins are absent from `parts/`.

If `character.md` is missing, if its `N` disagrees with the generated manifest, or if a band order has been swapped, **stop and fix `character.md` first** — never improvise a replacement table inside this document.

## 3. Nano Banana 3 Generation Strategy
1. **Pixel-Locked Inpainting / Isolation**: Always pass the canonical front master image as the visual reference when generating each component group, walking `character.md` §2's bands deepest-first. The inventory is `character.md` §6: generate every slot it lists, add no part it does not list, skip no slot. L/R pairs without `†` go in one batch (§3 of `character.md`); `†` parts are drawn once, in place, and never mirrored.
2. **Inpaint Under-Layers Generously**:
   - `body_inner` neck must extend upward well into the jawline (`+24px` past chin line) so tilting the head never exposes a gap.
   - `face_base` must have clean skin behind bangs, eyes, brows, and mouth.
   - `back_hair` must fill behind the neck and shoulders continuously.
   (Substitute the current character's equivalent IDs from `character.md` §6 when a band is renamed — the rule is "under-layer extends past the layer above it", not the specific ID.)
3. **Quota Fallback**: Prefer built-in `image-generator` subagent first. If quota-limited and the user provides a temporary Google AI Studio key, call `gemini-3-pro-image-preview` via a scratch script outside the repo, verify outputs, never commit the key, and remind the user to revoke it once finished.

### 3.1 Primary: native transparent RGBA PNG + full-canvas coordinate lock
`generate_image` has no `transparent_background` or `format` parameter, but the prompt decides the output: asking for **true alpha transparency** makes Nano Banana 3 save a lossless 8-bit RGBA `.png` (exterior `alpha = 0`, natively anti-aliased lineart, nothing to key). Isolated cutouts also tend to get auto-centered and rescaled, so every layer prompt must lock the canvas to the master sheet.

Append both blocks, word for word, to every layer prompt (master sheet included):

```text
Output: a PNG with a completely transparent background and a true alpha channel.
Everything outside the requested part must be fully transparent (alpha 0).
No checkerboard grid pattern, no solid white, black, grey or green background,
no drop shadow, no ground shadow, no frame or border.

Canvas lock: preserve 100% of the exact full-canvas 3:4 framing of the reference image
(864x1152), with the same pixel coordinates, scale and empty margins.
Do not crop, zoom, resize, rotate or recenter the part; it must sit exactly where it sits
in the reference so it can be stacked back onto the master sheet without moving.
```

Example layer prompt (front bangs):

```text
Using the attached front master sheet as the exact reference, draw ONLY the front bangs and
crown hair of this character, in the same anime cel shading and dark lineart.
Remove the face, eyes, ears, side locks, back hair and body completely.
<transparent block>
<canvas lock block>
```

Verify every returned file before rigging (stop and regenerate on any failure):
1. **It is really a PNG with alpha.** The saved file ends in `.png`, starts with the PNG signature (not `FF D8 FF`, which is JPEG under any name), and `hasNativeAlpha(png)` from `scripts/rigkit/index.mjs` is `true` (exterior pixels have `alpha == 0`). `loadRequiredPng` throws on JPEG data.
2. **No painted checkerboard.** A grey/white grid on an opaque image means the model drew the editor background instead of transparency; `detectFakeCheckerboard(png)` catches it and `extractLayerAlpha` refuses it.
3. **Still on the master canvas.** Same aspect ratio as the master. Nano Banana 3 may return a larger size at the same ratio (a 512² reference came back at 1024²); if so, downscale it to exactly `864×1152` first. Then `alphaBounds(png)` matches the same part in the master sheet within 1–2px (for example the bottom edge of the sleeves and the top edge of the bangs). If the part was recentered or rescaled, regenerate with the canvas lock moved to the start of the prompt rather than realigning by hand.

### 3.2 Fallback: `#00FF00` chroma green
Use this only when the backend returns opaque RGB images even with the §3.1 prompt. Replace the transparent block with:

```text
Background: one flat, perfectly uniform pure chroma green #00FF00 filling the whole canvas.
No gradient, no shadow, no green reflected onto the character, and no green anywhere on the character.
Output as a lossless PNG.
```

Keep the canvas lock block. If the tool still saves a `.jpg`, convert it to PNG first (`loadRequiredPng` rejects JPEG data so this cannot happen by accident); `chromaKeyGreen` unmixes the JPEG fringe (dark olive next to black lineart, dark teal next to blue lineart), but edges stay softer than a native RGBA sheet. Never use the green key on characters with green hair or clothing: pick another chroma color or go back to §3.1.

## 4. Automated Rig Extraction (`scripts/process_rig.mjs`)
Write a deterministic Node + `pngjs` pipeline that:
1. Loads each sheet with `loadRequiredPng` and runs `extractLayerAlpha(png, { label })` from `scripts/rigkit/index.mjs`: native RGBA sheets pass through untouched (no lossy re-keying); opaque `#00FF00` sheets fall back to `chromaKeyGreen` (soft alpha, despill, and unmixing of dark-olive / dark-teal JPEG fringes); painted checkerboards are rejected. Pass `mode: 'native'` once a whole pack is RGBA to fail fast on any sheet that slipped back to an opaque background.
2. Aligns generated sub-sheets onto the canonical `864×1152` coordinate space using landmark/centroid alignment against the master image.
3. Extracts facial micro-layers cleanly (separating sclera, iris, dual highlights, upper/lower lashes, crease, closed lids, mouth cavity/teeth/tongue/lips).
4. Crops every part to its tight alpha bounding box with `pad = 8px` (prevents WebGL linear sampling edge bleed).
5. Emits `public/model/parts/<id>.png` and `public/model/rig.json` with exact `bounds`, normalized `pivot`, `meshCols`, `meshRows`, `zIndex`, and relative `./model/parts/<id>.png` paths.
6. Verify extracted parts by compositing them in `zIndex` order to a sanity PNG and inspecting with `read_file` before writing renderer code.
7. Assert the three contract checks from `character.md` §5 before the output is considered valid, and derive `N` from the table rather than writing the number into the script:
   - the manifest has exactly `N` entries;
   - `zIndex` covers `0..N-1` with no gap and no duplicate;
   - `public/model/parts/` contains no mirror twin of any `†` row (`ribbon_L.*`, `hip_pouch_ribbon_R.*`, plus whatever the current table marks).

   Any failure means `character.md` and the generated sheets have drifted: re-derive `N`, re-order the table, re-split — do not hand-patch the manifest.
