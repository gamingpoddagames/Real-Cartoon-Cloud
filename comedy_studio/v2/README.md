# Comedy Studio V2 — Sinhala Comedy Stories

An **independent, free, original procedural 2D animation prototype**. This folder does not edit the Andare (`feature_films`) or Jungle (`jungle_engine`) pipelines.

## Working components

- SVG-based layered Sri Lankan town street, shopfronts, palms, roads and bus interior.
- Detailed animated red route-bus model with wheel rotation, windows and passengers.
- Female and male original character rigs, facial expressions, blinking and *timing-based* mouth motion.
- Sinhala dialogue data in `story.json` and Noto Sans Sinhala caption overlay when installed.
- FFmpeg MP4 export, with optional original recorded narration.
- GitHub-hosted automated safe **preview only**; nothing is automatically published.
- Optional 3840x2160 **upscaled** export (not native 4K illustration).

## Preview via GitHub (no PC required)

Go to **Actions → Comedy Studio V2 - Safe Preview → Run workflow**. Pick `preview` first; `hd` or `4k` take more processing time. Open the successful run and download its `comedy-v2-...` artifact ZIP, which contains the video and two storyboard stills.

Workflow: [comedy-v2.yml](../../.github/workflows/comedy-v2.yml)

## Local testing

Install Python 3.11+, FFmpeg and a Sinhala font (e.g. `fonts-noto-core` on Ubuntu), then:

```bash
python -m pip install -r comedy_studio/v2/requirements.txt
python comedy_studio/v2/scene.py
python comedy_studio/v2/render.py --seconds 10 --fps 15
```

Output: `comedy_studio/v2/output/comedy_v2_preview.mp4`.

Optional: export upscaled 4K by passing `--upscale-4k --fps 24`.

Optional narration: `--audio ./path/to/own_recording.wav` (the audio file must exist on the runner). Recording a real Sinhala voice and matching it to the acting remains separate work. There is **no synthesized voice** in the default preview.

## Limitations and release gate

This is a **working visual prototype**, not yet a production-quality episode. Current actions are stylized vector drawings; mouth opening is timed to story beats, **not audio-driven phoneme lip sync**. The opening/outro, natural walks, full buses with dynamic passenger activity, final source-specific script, authentic Sinhala performances, professional sound design and full story editing still need a proper creative pass.

Original demo dialogue in `story.json` is **not a verbatim reproduction** of the linked blog. Obtain rights or permission before adapting third-party written stories for publication.

Do not publish without viewing and approving the rendered video, checking dialogue/voice and story rights, verifying correct YouTube audience setting, and checking for accidental duplicate uploads.
