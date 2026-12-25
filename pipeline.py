"""Runs the seven agents over footage, or reports on performance.

    python3 pipeline.py run --input ./input --output ./output
    python3 pipeline.py report --metrics sample_metrics.csv
"""
import argparse
import os

import clipper
import editor
import growth_bot
import hook_writer
import moment_hunter
import publisher
import scout
from config import INPUT_DIR, OUTPUT_DIR


def run(input_dir=None, output_dir=None):
    input_dir = input_dir or INPUT_DIR
    output_dir = output_dir or OUTPUT_DIR

    footage = scout.scan_for_footage(input_dir)
    if not footage:
        print(f"SCOUT found nothing in {input_dir}. Drop a recording there and run again.")
        return []

    published = []
    for item in footage:
        video_path = item["path"]
        print(f"SCOUT found {item['name']}")

        moments = moment_hunter.find_moments(video_path)
        print(f"MOMENT HUNTER found {len(moments)} moment(s)")
        if not moments:
            continue

        clips = clipper.cut_clips(video_path, moments, output_dir=output_dir)
        print(f"CLIPPER cut {len(clips)} clip(s)")

        for index, clip in enumerate(clips):
            hook = hook_writer.generate_hook(clip, index=index)
            print(f"HOOK WRITER ({hook['source']}): {hook['hook']}")

            edited_name = f"edited_{os.path.basename(clip['path'])}"
            edited_path = os.path.join(output_dir, edited_name)
            editor.edit_clip(clip["path"], hook["hook"], edited_path)
            print(f"EDITOR wrote {edited_path}")

            manifests = publisher.prepare_for_platforms(
                edited_path, hook["hook"], hook["caption"], hook["hashtags"], output_dir=output_dir
            )
            print(f"PUBLISHER staged {len(manifests)} platform manifest(s)")
            published.extend(manifests)

    return published


def report(metrics_csv):
    ranked = growth_bot.rank_formats(growth_bot.load_metrics(metrics_csv))
    for entry in ranked:
        print(f"GROWTH BOT: {entry['format']} -> avg score {entry['avg_score']} ({entry['clips']} clip(s))")
    return ranked


def main():
    parser = argparse.ArgumentParser(description="GTA 6 clipping pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    run_cmd = sub.add_parser("run", help="scout footage and publish clips")
    run_cmd.add_argument("--input", default=INPUT_DIR)
    run_cmd.add_argument("--output", default=OUTPUT_DIR)

    report_cmd = sub.add_parser("report", help="rank clip formats from a metrics CSV")
    report_cmd.add_argument("--metrics", default="sample_metrics.csv")

    args = parser.parse_args()
    if args.command == "run":
        run(args.input, args.output)
    elif args.command == "report":
        report(args.metrics)


if __name__ == "__main__":
    main()
