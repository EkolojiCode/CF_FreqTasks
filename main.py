import csv
import json
import requests
from collections import Counter, defaultdict
import matplotlib.pyplot as plt


BASE_URL = "https://codeforces.com/api/problemset.problems"


# Rating buckets: (label, lower_bound_inclusive, upper_bound_exclusive)
RATING_BUCKETS = [
    ("0-1000", 0, 1000),
    ("1000-1200", 1000, 1200),
    ("1200-1400", 1200, 1400),
    ("1400-1600", 1400, 1600), 
    ("1600-1900", 1600, 1900),
    ("1900-2100", 1900, 2101), #2100 inclusive
]

def get_bucket_label(rating):
    """Return the label of the bucket that rating belongs to, or None."""
    if rating is None:
        return None
    for label, lo, hi in RATING_BUCKETS:
        if lo<=rating<hi:
            return label
    return None


def fetch_problems():
    resp = requests.get(BASE_URL, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") != "OK":
        raise RuntimeError(f"Codeforces API error: {data}")
    return data["result"]["problems"]



def build_tag_frequencies_by_bucket(problems):
    bucket_to_tag_counter = defaultdict(Counter)
    for p in problems:
        rating = p.get("rating")
        tags = p.get("tags", [])
        label = get_bucket_label(rating)
        if label is None:
            continue
        for t in tags:
            bucket_to_tag_counter[label][t]+=1
    return bucket_to_tag_counter


def print_summary(bucket_to_tag_counter, top_n=15):
    for label, _, _ in RATING_BUCKETS:
        cnt = bucket_to_tag_counter.get(label, Counter())
        total = sum(cnt.values())
        print(f"\nBucket {label}: {total} tag occurences across {len(cnt)} distinct tags")
        for tag, freq in cnt.most_common(top_n):
            print(f" {tag:25s} {freq}")



def plot_tag_barcharts(bucket_to_tag_counter, top_n=15, save_dir="plots"):
    import os
    os.makedirs(save_dir, exist_ok=True)
    for label, cnt in bucket_to_tag_counter.items():
        if not cnt:
            continue
        most_common = cnt.most_common(top_n)
        tags = [t for t, _ in most_common]
        freqs = [f for _, f in most_common]

        plt.figure(figsize=(10, 6))
        plt.bar(tags, freqs)
        plt.xticks(rotation=45, ha="right")
        plt.title(f"Top {top_n} tags for rating bucket {label}")
        plt.xlabel("Tag")
        plt.ylabel("Frequency")
        plt.tight_layout()
        plt.savefig(f"{save_dir}/tags_{label}.png", bbox_inches="tight")
        plt.close()
        print(f"Saved {save_dir}/tags_{label}.png")


def save_json(bucket_to_tag_counter, path="stats.json"):
    out = {
        label: dict(cnt.most_common())
        for label, cnt in bucket_to_tag_counter.items()
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Saved {path}")


def save_csv(bucket_to_tag_counter, path="stats.csv"):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rating_bucket", "tag", "count"])
        for label, cnt in bucket_to_tag_counter.items():
            for tag, freq in cnt.most_common():
                w.writerow([label, tag, freq])
    print(f"Saved {path}")


def main():
    print("Fetching problems from Codeforces API...")
    problems = fetch_problems()
    print(f"Fetched {len(problems)} problems")

    print("Building tag frequencies per rating bucket...")
    bucket_to_tag_counter = build_tag_frequencies_by_bucket(problems)

    print_summary(bucket_to_tag_counter, top_n=15)

    print("\nPlotting bar charts...")
    plot_tag_barcharts(bucket_to_tag_counter, top_n=15)

    print("\nSaving results...")
    save_json(bucket_to_tag_counter)
    save_csv(bucket_to_tag_counter)


if __name__ == "__main__":
    main()


