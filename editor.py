"""EDITOR: burns a caption and a punch-in zoom onto a clip with ffmpeg."""
import os
import subprocess


def _sanitize(text):
    return (
        text.replace("\\", "")
        .replace("'", "")
        .replace(":", "-")
        .replace("%", "pct")
        .strip()
    ) or "GTA 6"


def edit_clip(clip_path, hook_text, out_path, zoom=True):
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    safe_text = _sanitize(hook_text)

    filters = []
    if zoom:
        filters.append("crop=iw*0.9:ih*0.9")
    filters.append(
        f"drawtext=text='{safe_text}':x=(w-text_w)/2:y=h-60:fontsize=22:"
        "fontcolor=white:box=1:boxcolor=black@0.6"
    )

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", clip_path,
        "-vf", ",".join(filters),
        "-c:a", "copy",
        out_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not os.path.exists(out_path):
        raise RuntimeError(f"ffmpeg could not edit {clip_path}: {result.stderr[-400:]}")
    return out_path


if __name__ == "__main__":
    import sys

    edit_clip(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "GTA 6 clip", sys.argv[3])
