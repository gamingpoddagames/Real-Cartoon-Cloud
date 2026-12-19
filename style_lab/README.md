# Real Cartoon visual previews

In Actions, choose **Real Cartoon style previews** and **Run workflow**. Pick a look and download the resulting MP4 artifact. Each sample is a silent five-second rabbit and butterfly scene. This workflow needs no publishing credentials and never posts a video.

| Option | What it renders |
| --- | --- |
| illustrated | The production Cairo rabbit and painted forest, with a gaze target and independent ear motion |
| movie | A stylized Blender character with large eyes, animated whiskers attached to the head and jointed ears |
| natural | A smaller-eyed 3D variant with layered fur, woodland lighting and shallow depth of field |

The two 3D scenes are animation studies. They do not implement full episode staging, human rigs, lip sync or social publishing. The daily renderer continues to use 2D. It uses the new dialogue camera, time-of-day backgrounds, subtle forest camera moves and rabbit acting.

## Local reproduction

On Linux with Blender 4.3.2, ffmpeg with libx264, and system Python with python3-cairo, run one of these from the repository root.

```bash
bash style_lab/render.sh illustrated frames-2d
bash style_lab/render.sh movie frames-movie
bash style_lab/render.sh natural frames-natural
```

Each command writes to style_lab. The 3D studies sample at 704 by 396 and 18 fps, then filter and scale to 1280 by 720. The illustrated render uses 1280 by 720 at 24 fps. Use a separate output folder per style.
