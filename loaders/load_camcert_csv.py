"""Loads data/camcert_2026.csv (columns: title, date, link, cve_ids) into the database.
Safe to run again after correcting the file. Alerts we already have from the feed are not duplicated.
If anything in the file is wrong, nothing is loaded and the problem rows are listed."""
import csv
import json
import re
import sys
from datetime import date

import psycopg   # the address and password come from docker-compose.yml and .env

path = sys.argv[1] if len(sys.argv) > 1 else "/data/camcert_2026.csv"
try:
    with open(path, encoding="utf-8-sig", newline="") as f:   # utf-8-sig also accepts files saved by Excel
        rows = list(csv.DictReader(f))
except FileNotFoundError:
    sys.exit(f"File not found: {path}. Put camcert_2026.csv in the data folder.")
except UnicodeDecodeError:
    sys.exit("The Khmer text is not readable. In Excel, save as 'CSV UTF-8 (Comma delimited)'.")

if not rows:
    sys.exit("The file has no rows. Nothing was loaded.")
missing = {"title", "date", "link", "cve_ids"} - set(rows[0])
if missing:
    sys.exit(f"Missing columns: {', '.join(sorted(missing))}. Nothing was loaded.")

posts, problems, skipped = [], [], 0
for number, row in enumerate(rows, start=2):   # row 1 is the heading, as in Excel
    title, day, link, cves = ((row[c] or "").strip() for c in ("title", "date", "link", "cve_ids"))
    if not title or "??" in title or "\ufffd" in title:
        problems.append(f"row {number}: title is empty or its Khmer text is broken")
    if "camcert.gov.kh/" not in link.lower():
        problems.append(f"row {number}: link is not a camcert.gov.kh address: {link!r}")
    try:
        date.fromisoformat(day)
    except ValueError:
        problems.append(f"row {number}: date must look like 2026-11-26, not {day!r}")
    cves = cves.upper()
    if cves and not re.search(r"CVE-\d{4}-\d{4,}", cves):
        problems.append(f"row {number}: no valid CVE ID in {cves!r}")
    skipped += not cves
    posts.append({"title": title, "link": link, "published": day, "text": cves})

if problems:
    sys.exit("Nothing was loaded. Please fix:\n  " + "\n  ".join(problems))

with psycopg.connect() as db:
    count = "SELECT count(*) FROM silver.camcert_alerts"
    before = db.execute(count).fetchone()[0]
    db.execute("SELECT silver.load_camcert(%s::jsonb, 'csv')", [json.dumps(posts)])
    after = db.execute(count).fetchone()[0]
print(f"{len(rows)} rows read, {skipped} without CVE IDs skipped, {after - before} new alerts added, {after} alerts in total")
