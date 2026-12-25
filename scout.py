"""SCOUT: watches a local folder for footage and reports what's there.

The real post promised monitoring of "GTA 6 content" in general. There is no
free, keyless way to watch a Twitch stream or scrape a social feed without
logging in (and we're not building that - see README). So SCOUT watches a
folder instead: drop recordings in, it tells the rest of the pipeline what's
new.
"""
import os

from config import INPUT_DIR

VIDEO_EXTS = (".mp4", ".mkv", ".mov", ".webm", ".avi")


def scan_for_footage(input_dir=None):
    input_dir = input_dir or INPUT_DIR
    if not os.path.isdir(input_dir):
        return []
    found = []
    for name in sorted(os.listdir(input_dir)):
        if not name.lower().endswith(VIDEO_EXTS):
            continue
        path = os.path.join(input_dir, name)
        found.append({
            "path": path,
            "name": name,
            "size_bytes": os.path.getsize(path),
            "mtime": os.path.getmtime(path),
        })
    found.sort(key=lambda f: f["mtime"], reverse=True)
    return found


if __name__ == "__main__":
    import sys

    footage = scan_for_footage(sys.argv[1] if len(sys.argv) > 1 else None)
    if not footage:
        print(f"No footage found in {INPUT_DIR}")
    for f in footage:
        print(f"{f['name']}  ({f['size_bytes']} bytes)")
