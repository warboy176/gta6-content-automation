"""GROWTH BOT: ranks clip formats by performance, once you have real numbers.

We can't read TikTok/Reels/Shorts analytics without each platform's own API
and an approved app, so this reads a CSV you fill in yourself - most
creators can already export views/likes/shares per post. See
sample_metrics.csv for the expected columns.
"""
import csv
from collections import defaultdict


def load_metrics(csv_path):
    rows = []
    with open(csv_path, newline="") as f:
        for row in csv.DictReader(f):
            row["views"] = int(row["views"])
            row["likes"] = int(row["likes"])
            row["shares"] = int(row["shares"])
            row["watch_time_pct"] = float(row["watch_time_pct"])
            rows.append(row)
    return rows


def score(row):
    """Engagement per 100 views (shares weighted double), scaled by retention."""
    if row["views"] <= 0:
        return 0.0
    engagement = (row["likes"] + row["shares"] * 2) / row["views"] * 100
    return engagement * (row["watch_time_pct"] / 100)


def rank_formats(rows, group_by="format"):
    buckets = defaultdict(list)
    for row in rows:
        buckets[row[group_by]].append(score(row))
    ranked = [
        {"format": key, "avg_score": round(sum(scores) / len(scores), 3), "clips": len(scores)}
        for key, scores in buckets.items()
    ]
    ranked.sort(key=lambda r: r["avg_score"], reverse=True)
    return ranked


def winning_format(csv_path, group_by="format"):
    ranked = rank_formats(load_metrics(csv_path), group_by)
    return ranked[0] if ranked else None


if __name__ == "__main__":
    import sys

    for entry in rank_formats(load_metrics(sys.argv[1])):
        print(f"{entry['format']}: avg score {entry['avg_score']} over {entry['clips']} clip(s)")
