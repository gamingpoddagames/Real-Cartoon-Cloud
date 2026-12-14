"""Real-motion 2D cel animation from licensed moving footage.

This is a rotoscope-style *2D painted animation pass*, NOT a flat vector doll,
a 3D render, unmodified camera footage or generated human likenesses.

Natural human acting/walking and bus movement are retained from the real
film source. Original stock subjects do NOT act our Sinhala jokes; users are
explicitly told it is a visual proof-of-concept, never a completed dramatization.

No AI/paid accounts needed. OpenCV+FFmpeg, CPU on GitHub Actions.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np


def paint_cel(frame: np.ndarray) -> np.ndarray:
    """Paint every frame with stable 2D colors and fine contours.

    Flat colors are *quantized to the same exact palette every frame* to avoid
    random color-popping. Edge lines remain delicate to preserve human faces.
    """
    if frame.ndim != 3 or frame.shape[2] != 3:
        raise ValueError("Expected 3-channel BGR video")
    smoothed = cv2.edgePreservingFilter(
        frame, flags=1, sigma_s=42, sigma_r=0.15
    )
    lab = cv2.cvtColor(smoothed, cv2.COLOR_BGR2LAB)
    light, a, b = cv2.split(lab)
    light = np.clip(
        np.round(light.astype(np.float32) / 255 * 19) / 19 * 255,
        0, 255
    ).astype(np.uint8)
    a = np.clip(
        np.round((a.astype(np.float32) - 128) / 13) * 13 + 128,
        0, 255
    ).astype(np.uint8)
    b = np.clip(
        np.round((b.astype(np.float32) - 128) / 13) * 13 + 128,
        0, 255
    ).astype(np.uint8)
    cel = cv2.cvtColor(cv2.merge((light, a, b)), cv2.COLOR_LAB2BGR)
    edges = cv2.Canny(
        cv2.cvtColor(smoothed, cv2.COLOR_BGR2GRAY),
        64, 149, L2gradient=True
    )
    on = edges > 0
    ink = np.array([36, 39, 48], dtype=np.float32)
    cel[on] = (
        cel[on].astype(np.float32) * 0.65 + ink * 0.35
    ).clip(0, 255).astype(np.uint8)
    return cel


def probe(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,width,height",
         "-of", "json", str(path)],
        text=True
    )
    return json.loads(out)


def process(source: Path, dest: Path) -> Path:
    """Retain every REAL motion frame + Sinhala voice track; alter only paint."""
    source = Path(source)
    dest = Path(dest)
    if not source.is_file():
        raise FileNotFoundError(source)
    dest.parent.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(source))
    if not cap.isOpened():
        raise RuntimeError("Cannot decode real camera footage")
    width = round(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if width < 320 or height < 240 or fps <= 0:
        raise RuntimeError("Invalid source video dimensions or frame rate")
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s:v", f"{width}x{height}", "-r", f"{fps:.8f}",
        "-i", "pipe:0", "-i", str(source),
        "-map", "0:v:0", "-map", "1:a:0?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart", "-shortest", str(dest),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    frames = 0
    try:
        while True:
            ok, image = cap.read()
            if not ok:
                break
            output = paint_cel(image)
            assert proc.stdin is not None
            proc.stdin.write(output.tobytes())
            frames += 1
            if frames % 48 == 0:
                print(
                    f"2D painted {frames} frames ({frames/fps:.2f} seconds)",
                    flush=True
                )
        assert proc.stdin is not None
        proc.stdin.close()
        rc = proc.wait(timeout=150)
        if rc != 0:
            err = proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
            raise RuntimeError("2D render failed: " + err[-1500:])
    finally:
        cap.release()
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    if frames < 24 or not dest.is_file() or dest.stat().st_size < 200_000:
        raise RuntimeError("Incomplete 2D cartoon output")
    orig, rendered = probe(source), probe(dest)
    orig_d = float(orig["format"]["duration"])
    new_d = float(rendered["format"]["duration"])
    if abs(orig_d-new_d) > .3:
        raise RuntimeError(
            f"Audio/video duration mismatch {orig_d} vs {new_d}"
        )
    report = {
        "status": "2D motion-paint preview rendered",
        "not_real_live_action": True,
        "visual_style": "rotoscope-style, 2D cel palette and delicate hand-ink simulation",
        "human_motion": "preserved from lawful actual filmed subjects",
        "story_acted_by_original_stock_people": False,
        "genuine_hand_drawn_frame_by_frame": False,
        "source": str(source),
        "output": str(dest),
        "resolution": [width, height],
        "fps": fps,
        "frames": frames,
        "duration_seconds": new_d,
        "public_uploaded": False,
    }
    (dest.parent / "2d_motion_review.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("output")
    args = parser.parse_args()
    process(Path(args.source), Path(args.output))
