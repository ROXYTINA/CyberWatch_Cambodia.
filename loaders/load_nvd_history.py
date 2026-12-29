"""Loads one yearly NVD file into the database: python load_nvd_history.py 2023
Safe to run again: a record is replaced only if the file has a newer version of it.
If anything fails, nothing from that year is saved."""
import lzma
import sys

import psycopg   # the address and password come from docker-compose.yml and .env

SAVE = """
    INSERT INTO bronze.cve_raw AS old (cve_id, record)
    SELECT v->>'id', v FROM jsonb_array_elements(%s::jsonb) v
    ON CONFLICT (cve_id) DO UPDATE SET record = excluded.record, fetched_at = now()
    WHERE (excluded.record->>'lastModified')::timestamp > (old.record->>'lastModified')::timestamp
    RETURNING xmax = 0   -- true = new record, false = replaced an older one"""

year = int(sys.argv[1])
new = replaced = total = 0


def save(records):
    """Send a group of records to the database and count what happened to them."""
    global new, replaced, total
    answers = [row[0] for row in db.execute(SAVE, ["[" + ",".join(records) + "]"])]
    new += answers.count(True)
    replaced += answers.count(False)
    total += len(records)


with psycopg.connect() as db, lzma.open(f"/data/nvd_history/CVE-{year}.json.xz", "rt", encoding="utf-8") as file:
    # The 2026 file is 784 MB when unpacked, so we read it line by line.
    # Each record starts with a line "    {" and ends with "    }" (exactly 4 spaces).
    records, lines = [], None
    for line in file:
        if line.startswith('  "timestamp"'):
            file_time = line.split('"')[3]
        elif line.startswith('  "cve_count"'):
            expected = int(line.split(":")[1].strip(" ,\n"))
        elif line == "    {\n":
            lines = [line]
        elif lines is not None:
            if line.startswith("    }"):
                records.append("".join(lines) + "}")
                lines = None
                if len(records) == 1000:
                    save(records)
                    records = []
            else:
                lines.append(line)
    if records:
        save(records)
    if total != expected:
        sys.exit(f"The file should hold {expected} records but {total} were read. Nothing was saved.")

    # Note this load, so that the next NVD collection asks for everything changed since the file was made.
    db.execute("""INSERT INTO bronze.runs (date_type, window_start, window_end, finished_at, records)
                  VALUES ('history', make_date(%s, 1, 1), %s, clock_timestamp(), %s)""", [year, file_time, total])
    in_year, everything = db.execute("SELECT count(*) FILTER (WHERE cve_id LIKE %s), count(*) FROM bronze.cve_raw",
                                     [f"CVE-{year}-%"]).fetchone()

print(f"{year}: {total:,} records in the file: {new:,} new, {replaced:,} replaced an older version, "
      f"{total - new - replaced:,} already up to date")
print(f"      Now in the database: {in_year:,} for {year}, {everything:,} in total")
