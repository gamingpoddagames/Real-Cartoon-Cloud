# Real Cartoon — 2D Drawing Studio

An **original, editable 2D illustration plug-in** for Real Cartoon Cloud.

**Goal:** characters with real human proportions and expressive, easy-to-animate line-art; the same clean 2D language extends to buses, trees, houses, village streets, shops, tuk-tuks, dogs, plants, benches and street lights. The visual reference is the user's front / three-quarter / side / expression character sheet. No source image is traced or re-used as a sprite.

## What is installed

- `illustrator.py`: deterministic SVG-based drawing engine. 11 independently composable asset types. Front, three-quarter and side views; adult male and female outfit presets; basic walk, talk, wave, standing-on-bus rail and facial-expression poses.
- `composer.py`: a JSON-based scene-composer plug-in, so an episode can choose and move characters/props/places without hard-coding them into the renderer.
- `scenes/bus_story.json`: editable sample street / bus / human motion staging.
- `scenes/living_village.json`: editable village/household sample.
- `.github/workflows/drawing-studio.yml`: free **GitHub-hosted** workflow generating editable SVG, still PNGs and 2D moving MP4 previews. No PC required, no Facebook/YouTube posting.

## Run (done automatically by GitHub Actions)

```bash
python -m pip install cairosvg pillow
python drawing_studio/illustrator.py --mode character_sheet --output drawing_studio/output/character_sheet.png --svg drawing_studio/output/character_sheet.svg
python drawing_studio/illustrator.py --mode street --output drawing_studio/output/street.png
python drawing_studio/illustrator.py --mode village --output drawing_studio/output/village.png
python drawing_studio/composer.py drawing_studio/scenes/bus_story.json --output drawing_studio/output/custom_scene.png
python drawing_studio/composer.py drawing_studio/scenes/bus_story.json --video --seconds 4 --fps 12 --output drawing_studio/output/custom_scene.mp4
```

Scenes can add any registered 2D `type`, position `x`, `y`, `scale`, `depth`, `pose`, `kind`, and `animation`. The drawing registry exposes `@register("new-type")` for future lifelike assets. SVG and scene JSON are editable source assets.

## Realism and quality gates

- This system is **2D vector drawing**, not 3D, stock footage, face-swap or photorealistic video.
- The reference sheet has substantially more detailed illustration than the current procedural character drawing. **Passing Python tests proves functionality, not equal artistic quality.** Better art comes from separately illustrated and rigged expression / joint layers, then animating those layers; code alone won't automatically replicate a hand-illustrated reference.
- The short video preview is a motion / illustration systems test, **not a finished lip-synced acted story**.
- Current outputs are generated without paid API keys, GPU or human uploads. GitHub Actions execution is subject to GitHub-hosted runner quotas.
- **No publication** occurs in this workflow. Existing Andare, Jungle and Comedy video pipelines are unchanged.
