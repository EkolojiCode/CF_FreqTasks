# Codeforces Stats

Counts frequerency tags of Codeforces.

## Init
pip install -r requirements.txt
python cf_stats.py

## Exit
- stdout: top-15 tags for each range
- plots/tags_<bucket>.png — barchart
- stats.json — {bucket: {tag: count}}
- stats.csv —  bucket,tag,count