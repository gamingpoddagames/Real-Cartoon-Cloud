"""Prepare a Gami episode for the existing Andare/Jungle social publishers.

This only packages metadata after the normal Gami renderer has produced and
verified its video. It never uploads or publishes anything.
"""
import hashlib
import json
from pathlib import Path
import av
from PIL import Image


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    root = Path("feature_output")
    story = next(iter(load("series_selected.json").values()))
    verification = load(root / "verification.json")
    metadata = load(root / "youtube_metadata.json")
    thumbnail_manifest = load(root / "thumbnail_manifest.json")
    quality = load(root / "gami_quality.json")

    assert story.get("series_profile") == "gami", "Selected story is not a Gami episode"
    assert story.get("id") == "gami-lost-purse", "Unexpected Gami episode; review story selection"
    assert len(story["scenes"]) == 8 and sum(len(scene["rows"]) for scene in story["scenes"]) == 27
    assert all(scene.get("gami_location") for scene in story["scenes"]), "Gami location metadata missing"
    assert verification["id"] == story["id"] == metadata["story_id"]
    assert verification["dialogue_language"] == "si-LK"
    assert verification["subtitle_style"] == "verified_sinhala_unicode_v3"
    assert verification["speaker_acting_checks"] > 0
    assert verification["motion_checks"] > 0
    assert verification["scenes"] == len(story["scenes"])
    assert verification["lines"] == sum(len(scene["rows"]) for scene in story["scenes"])
    assert quality["numeric_status"] == "pass", "Gami numeric quality checks did not pass"
    assert quality["release_approved"] is False, "Visual approval must remain a separate human decision"

    video_name = verification["video"]
    assert Path(video_name).name == video_name and video_name.endswith(".mp4")
    video = root / video_name
    thumbnail = root / "thumbnail.jpg"
    assert video.is_file() and thumbnail.is_file()
    with av.open(str(video)) as media:
        stream = media.streams.video[0]
        assert (stream.width, stream.height) == (3840, 2160)
        assert float(stream.average_rate) == 30
        assert stream.sample_aspect_ratio == 1
        assert len(media.streams.audio) > 0
        assert stream.frames == verification["stream_verification"]["frames"]
        assert abs(stream.frames / 30 - verification["duration"]) < 0.05
    with Image.open(thumbnail) as image:
        assert image.format == "JPEG" and image.size == (1280, 720)
        image.verify()
    digest = hashlib.sha256(thumbnail.read_bytes()).hexdigest()
    assert thumbnail_manifest["story_id"] == story["id"]
    assert thumbnail_manifest["style"] == "original_cast_poster"
    assert thumbnail_manifest["sha256"] == digest

    metadata["title"] = f'{story["title"]} | Gami Katha | Real Cartoon'
    metadata["description"] = (
        f'{story["title"]} — මුල් ශ්‍රී ලාංකික ගැමි කතාවක් ඇසුරෙන් නිර්මාණය කළ '
        "සිංහල 2D කාටූන් කතාවක්.\n\n"
        "🎬 Real Cartoon | Gami Katha\n"
        "අලුත් සිංහල කාටූන් නැරඹීමට අපේ නාලිකාව Subscribe කරන්න. "
        "වීඩියෝව යාළුවන් සමඟ Share කරන්න.\n\n"
        "#RealCartoon #GamiKatha #SinhalaCartoon #SriLanka #CartoonWorld"
    )
    metadata["tags"] = [
        "Gami Katha", "Sinhala cartoon", "Real Cartoon", "Sri Lankan village",
        "සිංහල කාටූන්", "ගැමි කතා", "Cartoon World"
    ]
    metadata["genre_kind"] = "rasakatha"
    metadata["series_profile"] = "gami"
    assert len(metadata["title"]) <= 100
    assert sum(len(tag) + 2 for tag in metadata["tags"]) <= 500
    save(root / "youtube_metadata.json", metadata)
    verification["series_profile"] = "gami"
    verification["category"] = "rasakatha"
    save(root / "verification.json", verification)
    print("Gami social package ready:", story["id"], flush=True)


if __name__ == "__main__":
    main()
