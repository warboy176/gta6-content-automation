"""MOMENT HUNTER: finds the segments of a video worth clipping.

This is a heuristic, not an AI judge of "good gameplay". It runs ffmpeg's
freezedetect filter to find static stretches - menus, loading screens, AFK
time - and treats everything else as a candidate moment, scored by how long
the action runs. If a video never freezes, the whole thing comes back as one
moment. See README "honest limits" for when that heuristic falls short.
"""
import subprocess

from config import FREEZE_MIN_DURATION, FREEZE_NOISE_DB, MAX_MOMENTS, MIN_MOMENT_SECONDS


def _probe_duration(video_path):
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError(f"ffprobe could not read {video_path}: {result.stderr[-300:]}")
    return float(result.stdout.strip())


def _freeze_intervals(video_path):
    cmd = [
        "ffmpeg", "-i", video_path,
        "-vf", f"freezedetect=n={FREEZE_NOISE_DB}:d={FREEZE_MIN_DURATION}",
        "-map", "0:v", "-f", "null", "-",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    starts, ends = [], []
    for line in result.stderr.splitlines():
        line = line.strip()
        if "freeze_start:" in line:
            starts.append(float(line.split(":")[-1]))
        elif "freeze_end:" in line:
            ends.append(float(line.split(":")[-1]))
    return list(zip(starts, ends))


def find_moments(video_path, max_moments=None, min_duration=None):
    max_moments = max_moments or MAX_MOMENTS
    min_duration = MIN_MOMENT_SECONDS if min_duration is None else min_duration

    duration = _probe_duration(video_path)
    freezes = _freeze_intervals(video_path)

    cursor = 0.0
    candidates = []
    for start, end in freezes:
        if start - cursor >= min_duration:
            candidates.append((cursor, start))
        cursor = min(max(cursor, end), duration)
    if duration - cursor >= min_duration:
        candidates.append((cursor, duration))

    moments = [
        {"start": round(s, 2), "end": round(e, 2), "duration": round(e - s, 2), "score": round(e - s, 2)}
        for s, e in candidates
    ]
    moments.sort(key=lambda m: m["score"], reverse=True)
    return moments[:max_moments]


if __name__ == "__main__":
    import sys

    for m in find_moments(sys.argv[1]):
        print(f"{m['start']}s -> {m['end']}s  (score {m['score']})")
