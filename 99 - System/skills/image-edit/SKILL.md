---
name: image-edit
description: Edit an EXISTING image from a plain-English instruction, resize/move/remove an element, swap a logo, clean an artefact, recolour, extend a background, via Gemini's "Nano Banana" image-editing models. Use when the user wants to tweak a photo, render, mockup, or screenshot ("shrink the logo on this sign", "remove that object", "make the wall blue", "fix this render") rather than generate a brand-new image (that's the asset-gen generate.py / Imagen path). Triggers on "edit this image", "tweak this render/photo/mockup", "image-edit", "fix the [X] in this picture".
---

# image-edit

Surgical edits to an existing image via Gemini image-editing models (the "Nano Banana"
family). Keeps the supplied image and changes only what you ask. This is the right tool
when hand-coded pixel editing (inpaint/composite) is too fiddly, e.g. removing or resizing
a baked-in element on a textured/lit background.

**Not** for making new images from scratch: that's `a dedicated image-generation tool`
(Imagen). This skill is the EDIT counterpart, same Gemini key.

**Photorealism (standing rule, 2026-06-23):** for ANY edit or generation meant to look like a real
photo, build the prompt with the recipe in `your photorealism prompt guide`
(camera + lens + aperture, one motivated light source, film grain + real noise, candid framing, and the
anti-AI kill-list: never 8k / masterpiece / hyperreal / smooth-skin / HDR). Plain clean prompts read as
AI; that guide is how Gemini images pass as real. Always Read the output and regenerate if it still looks
rendered.

## The tool
`.claude/skills/asset-gen/edit.py` (run with that folder's `.venv`).

```bash
./.venv/bin/python3 edit.py \
  --image  "/abs/path/input.jpg" \
  --instruction "<what to change; say explicitly what to KEEP unchanged>" \
  --out    "/abs/path/output.jpg"
# optional: --ref clean-logo.png (repeatable) to supply reference art
#           --model gemini-2.5-flash-image   (cheaper/faster than the default Pro)
#           --list-models                    (see what the key can access)
```

- Default model: `gemini-3-pro-image` (Nano Banana Pro, best fidelity for surgical edits).
  Cheaper pass: `gemini-2.5-flash-image`.
- Output is auto-resized back to the input's dimensions (use `--no-keep-size` to skip).

## Writing a good instruction (this is 80% of the result)
1. Name the target precisely ("the company logo on the glass sign").
2. Say the change in concrete terms ("reduce to ~80% of its size, keep it centred").
3. **List what must stay identical** ("keep the glass, lighting, partner logos, banner, and
   the rest of the scene pixel-identical"). Models drift on un-mentioned regions, pin them.
4. Keep colours/style explicit if they matter ("navy waves, gold 'Tax', keep it sharp").
5. One change per run. For multiple edits, chain runs (edit the output again).

## Prerequisite: billing must be enabled on the Gemini key
Image editing is **paid-only**. If you see `429 RESOURCE_EXHAUSTED ... free_tier ... limit: 0`,
the key's Google project has no billing. One-time fix (the user only):
1. Go to https://aistudio.google.com/  ->  the project for this API key.
2. Enable billing / "Set up Billing" (Google Cloud project behind the key).
3. Re-run. Cost is small: Nano Banana ~US$0.04/image, Nano Banana Pro ~US$0.13+ depending on
   output resolution. Pennies per edit; automate freely once on.

## Cost / when to reach for it
- Cheap enough to iterate. Prefer it over hand-coded inpaint/composite for any edit on a
  lit/textured background, or any "make it look right" tweak where exact pixels are hard.
- For brand-new imagery, use `generate.py` (Imagen). For free stock, `fetch_stock.py`.

## Convention
Write outputs as `(C) ... (preview).jpg` next to the source, show the user, and only
overwrite an original on his explicit OK (same as the rest of the design workflow).
```

## Learned rules
<!-- Append dated one-line corrections here via /learn. Read this section before each run. -->
- 2026-06-23: Logo/element on frosted glass or a lit 3D-render surface: never flat-fill or reconstruct the whole face (it flattens shading and leaves a visible inner patch). Either inpaint ONLY the old element's exact shape, or for a pure relocation move the actual rendered logo pixels (perspective- and brightness-matched, alpha-matting only the ink). These are 2D photo-surgery problems: reach for the Gemini Nano Banana edit, not pixel-by-pixel hand-coding.
- 2026-07-15: Surgical single-element swap in a detailed multi-tile render (e.g. replacing one logo tile in a logo grid): do NOT use full-image regeneration, it drifts and garbles the neighbouring tiles and text. Use deterministic PIL instead: restore the pristine pixels, reconstruct the background gradient, composite the official logo PNG at exact coordinates, and preserve the logo's TRUE aspect ratio (never squash it to fit the tile).
