"""CLIPPER: cuts a long video into short clips at the moments it's given."""
import os
import subprocess

from config import OUTPUT_DIR


def cut_clips(video_path, moments, output_dir=None):
    output_dir = output_dir or OUTPUT_DIR
    os.makedirs(output_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(video_path))[0]

    clips = []
    for i, moment in enumerate(moments):
        out_path = os.path.join(output_dir, f"{base}_clip{i}.mp4")
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", str(moment["start"]), "-to", str(moment["end"]),
            "-i", video_path,
            "-c:v", "libx264", "-c:a", "aac", "-movflags", "+faststart",
            out_path,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0 or not os.path.exists(out_path):
            raise RuntimeError(f"ffmpeg could not cut moment {i}: {result.stderr[-400:]}")
        clips.append({**moment, "path": out_path})
    return clips


if __name__ == "__main__":
    import sys

    from moment_hunter import find_moments

    video = sys.argv[1]
    for clip in cut_clips(video, find_moments(video)):
        print(clip["path"])
