"""PUBLISHER: packages an edited clip for each platform. No auto-posting.

There's no free, rules-respecting way to push a video straight to TikTok,
Reels or Shorts without an app review and OAuth tokens for that account. So
PUBLISHER does the part that's actually free: it copies the clip into a
per-platform folder next to a manifest (title, caption, hashtags, whether it
needs a vertical recrop) and leaves it ready for a human to upload.
"""
import json
import os
import shutil
import subprocess

from config import OUTPUT_DIR, PLATFORMS


def _probe_dims(path):
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=s=x:p=0", path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        width, height = result.stdout.strip().split("x")
        return int(width), int(height)
    except ValueError:
        return None, None


def prepare_for_platforms(clip_path, hook, caption, hashtags, platforms=None, output_dir=None):
    platforms = platforms or list(PLATFORMS.keys())
    output_dir = output_dir or OUTPUT_DIR
    width, height = _probe_dims(clip_path)
    is_vertical = bool(width and height and height > width)

    manifest_paths = []
    for platform in platforms:
        spec = PLATFORMS.get(platform)
        if not spec:
            continue
        platform_dir = os.path.join(output_dir, "ready", platform)
        os.makedirs(platform_dir, exist_ok=True)

        dest_clip = os.path.join(platform_dir, os.path.basename(clip_path))
        shutil.copyfile(clip_path, dest_clip)

        manifest = {
            "platform": platform,
            "clip": dest_clip,
            "title": hook,
            "caption": caption,
            "hashtags": hashtags,
            "target_aspect": spec["aspect"],
            "max_seconds": spec["max_seconds"],
            "source_dims": {"width": width, "height": height},
            "needs_recrop_to_vertical": not is_vertical,
            "status": "ready_for_manual_upload",
        }
        manifest_path = dest_clip + ".json"
        with open(manifest_path, "w") as f:
            json.dump(manifest, f, indent=2)
        manifest_paths.append(manifest_path)
    return manifest_paths


if __name__ == "__main__":
    import sys

    paths = prepare_for_platforms(sys.argv[1], "A hook", "A caption", ["#GTA6"])
    for p in paths:
        print(p)
