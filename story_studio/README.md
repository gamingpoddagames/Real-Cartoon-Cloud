# Sinhala Story-to-Cartoon Studio

Free offline original story -> roles, locations, pose plan, PNG/SVG review scenes and nonpublic MP4. This is separate from existing Andare/Jungle/Comedy workflows.

## What's built

- Character catalog: 12 reusable Sri Lankan roles, including male/female passengers, driver, conductor, grandparent, schoolchildren, king, Andare, villager and dog.
- Background library: bus stop, inside bus, village, home, school, palace, forest, market, road and river. Each is drawn as original independent 2D SVG backdrop.
- Sinhala-script cue matcher identifies scene and actor aliases in both Sinhala and English. Stage directions control sits, talks, waves and rail grips.
- JSON storyboard and Sinhala dialogue timings produced before any video. Inside-bus walk animation is suppressed by design.
- Optional licensed hand-painted/illustrated transparent PNGs from this repo override placeholder SVG character artwork and backgrounds.
- No paid AI API, 3D, or connected Windows PC required. GitHub Actions creates preview artifacts on push/dispatch; publication stays off.

## Add art that actually matches the reference

Place original/authorized transparent PNG art under story_studio/assets/characters/young_man/stand.png, then optionally sit.png, talk.png, front.png, side.png, walk.png. Place original detailed scene paintings under story_studio/assets/backgrounds/bus_inside.png etc. Each used image must have rights/provenance and approved:true in story_studio/assets/credits.json keyed character/young_man/stand or background/bus_inside.

The user's earlier character-sheet picture is STYLE REFERENCE ONLY. It is not being falsely extracted as animation-ready layered art. Procedural SVG fallback is a storyboard placeholder, not final illustration quality; asset_audit.json reports every missing approved artwork.

## Original demonstration stories

- story_studio/stories/bus_comedy_original.txt has bus stop / bus interior with seat and handrail poses.
- story_studio/stories/village_school_original.txt has village / classroom / home. It proves the scene selector is not limited to buses.

Example script format:

    දර්ශනය: බස් නැවතුම
    තරුණ මගියා: මේ බස් එක යනවද?
    කාන්තාව: ඔව්.
    දර්ශනය: බස් එක ඇතුළේ
    [කාන්තාව වාඩි වෙයි]
    මගියා: මෙතැන ඉඩ තියෙනවද?

## Review outputs

Run automatic workflow: .github/workflows/story-studio-preview.yml
Or run locally with CairoSVG, Pillow, FFmpeg:

    python story_studio/engine.py --story story_studio/stories/bus_comedy_original.txt --output story_studio/output

Outputs: storyboard.json, asset_audit.json, dialogue_timing.json, scene_XX.svg, scene_XX.png and short silent story_to_cartoon_preview.mp4. Original Sinhala text remains in JSON to avoid broken text overlays; natural Sinhala voice and lip-sync are NOT verified. Do not publish until original approved art and voice are available.

## Limits and honesty

Script matching is deterministic keyword/role based, not a generative understanding of every unusual story. Unknown references remain narration and can require review. Approved illustrated stills do not automatically supply a natural walk/face rig. Full cinematic animation requires additional pose layers. No public social uploads are performed.
