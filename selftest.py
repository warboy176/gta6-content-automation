#!/usr/bin/env python3
"""End-to-end selftest: runs all seven agents on a synthetic video and a
canned metrics CSV. No real network or LLM calls - see _canned_model_reply.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import clipper
import editor
import growth_bot
import hook_writer
import moment_hunter
import publisher
import scout

WORKDIR = os.path.join(HERE, ".selftest_tmp")


def _build_sample_video(path):
    """4s frozen, 5s motion, 4s frozen, 3s motion - so MOMENT HUNTER has two
    known, distinct moments to find at fixed timestamps."""
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", "color=c=black:s=320x240:r=10:d=4",
        "-f", "lavfi", "-i", "testsrc2=s=320x240:r=10:d=5",
        "-f", "lavfi", "-i", "color=c=gray:s=320x240:r=10:d=4",
        "-f", "lavfi", "-i", "testsrc2=s=320x240:r=10:d=3",
        "-filter_complex", "[0:v][1:v][2:v][3:v]concat=n=4:v=1:a=0[outv]",
        "-map", "[outv]", "-c:v", "libx264", "-pix_fmt", "yuv420p", path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"could not build sample video: {result.stderr[-400:]}")


def _canned_model_reply(prompt):
    # CANNED MODEL REPLY -- fixed text, not a network call. Keeps the selftest
    # deterministic and offline while still exercising the real parsing path.
    return '{"hook": "GTA 6 just broke physics.", "caption": "You will not believe this GTA 6 clip. #GTA6"}'


def _canned_bad_reply(prompt):
    # CANNED MODEL REPLY -- deliberately not JSON, to exercise the template fallback.
    return "sorry, I can't help with that."


def main():
    checks = []

    if os.path.isdir(WORKDIR):
        shutil.rmtree(WORKDIR)
    input_dir = os.path.join(WORKDIR, "input")
    output_dir = os.path.join(WORKDIR, "output")
    os.makedirs(input_dir, exist_ok=True)

    # 1. SCOUT
    video_path = os.path.join(input_dir, "stream_recording.mp4")
    _build_sample_video(video_path)
    footage = scout.scan_for_footage(input_dir)
    checks.append(("SCOUT finds the dropped footage", len(footage) == 1 and footage[0]["name"] == "stream_recording.mp4"))

    # 2. MOMENT HUNTER
    moments = moment_hunter.find_moments(video_path)
    checks.append(("MOMENT HUNTER finds both motion segments", len(moments) == 2))
    checks.append(("MOMENT HUNTER sorts best-first", moments == sorted(moments, key=lambda m: m["score"], reverse=True)))
    checks.append(("MOMENT HUNTER's top pick is the 5s segment at 4s-9s", moments[0]["start"] == 4.0 and moments[0]["end"] == 9.0))

    # 3. CLIPPER
    clips = clipper.cut_clips(video_path, moments, output_dir=output_dir)
    checks.append(("CLIPPER cuts one file per moment", len(clips) == len(moments)))
    checks.append(("CLIPPER's clips are real, non-empty files", all(os.path.getsize(c["path"]) > 0 for c in clips)))

    # 4. HOOK WRITER (canned replies only - no network)
    hook_from_model = hook_writer.generate_hook(moments[0], index=0, call_fn=_canned_model_reply)
    checks.append((
        "HOOK WRITER uses the model's hook when the reply parses",
        hook_from_model["hook"] == "GTA 6 just broke physics." and hook_from_model["source"] == "model",
    ))
    hook_from_fallback = hook_writer.generate_hook(moments[1], index=1, call_fn=_canned_bad_reply)
    checks.append((
        "HOOK WRITER falls back to a template when the reply isn't JSON",
        hook_from_fallback["source"] == "template" and bool(hook_from_fallback["hook"]),
    ))

    # 5. EDITOR
    edited_path = os.path.join(output_dir, "edited_clip0.mp4")
    editor.edit_clip(clips[0]["path"], hook_from_model["hook"], edited_path)
    checks.append(("EDITOR produces a captioned, zoomed clip", os.path.exists(edited_path) and os.path.getsize(edited_path) > 0))

    # 6. PUBLISHER
    manifest_paths = publisher.prepare_for_platforms(
        edited_path, hook_from_model["hook"], hook_from_model["caption"], hook_from_model["hashtags"],
        output_dir=output_dir,
    )
    checks.append(("PUBLISHER stages a manifest for every platform", len(manifest_paths) == 3))
    manifests = [json.load(open(p)) for p in manifest_paths]
    all_ready = all(m["status"] == "ready_for_manual_upload" and os.path.exists(m["clip"]) for m in manifests)
    checks.append(("PUBLISHER's manifests point at real, ready clips", all_ready))

    # 7. GROWTH BOT
    metrics_path = os.path.join(HERE, "sample_metrics.csv")
    best = growth_bot.winning_format(metrics_path)
    checks.append(("GROWTH BOT picks the known winning format from the sample data", best is not None and best["format"] == "zoom_caption"))

    shutil.rmtree(WORKDIR, ignore_errors=True)

    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(("PASS" if ok else "FAIL"), "-", name)

    if failed:
        print(f"\n{len(failed)} check(s) failed")
        sys.exit(1)

    print("SELFTEST PASS")


if __name__ == "__main__":
    main()
