# CyberWatch Cambodia: Cambodia Cybersecurity Advisory Monitoring and Analytics Using Automated ETL and AI

University Data Mining final project, done as a group. Presentation is the week of 28 December 2026 (exact date unconfirmed, so be ready by Monday 28). The report comes later. Every member must be able to explain every part: keep code short, comment it in plain English, and explain each step as you go.

## Question
Which software vulnerabilities is Cambodia being warned about, how severe are they, and are attackers already using them?

## Teacher's requirements
1. Online data source, with a reason for choosing real-time or scheduled collection
2. ETL pipeline (n8n or Make.com strongly recommended)
3. Database or warehouse (Bronze/Silver/Gold: ask whether required; we include it either way)
4. Dashboard and/or AI result. Training an existing model earns a bonus; do not build one from scratch.

## Pipeline
NVD + CamCERT + CISA KEV -> n8n (scheduled) -> PostgreSQL (bronze, silver, gold) -> DistilBERT severity estimate -> dashboard

All three sources join on the **CVE ID**.

| Source | Role | Schedule | Address |
|---|---|---|---|
| NVD | Main source; trains the AI | every 6 hours | https://services.nvd.nist.gov/rest/json/cves/2.0 (works) |
| CamCERT | What Cambodia was warned about | daily | https://feeds.feedburner.com/camcertnationalcertofcambodia (RSS, checked) |
| CISA KEV | Vulnerabilities attackers have really used | daily | https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json (checked) |

Why scheduled: these sources publish records to be polled. They are not event streams.

## Decisions: do not reopen without asking
- No more sources before the presentation. Cloudflare Radar only if everything else is done (needs an API token, no CVE IDs). Not Shadowserver: its terms forbid scraping.
- No Spark, Kafka or Hadoop.
- Label model output "AI estimate", never an official score.
- Severity = how bad it could be. KEV = known to be used in attacks. Never mix the two up.
- KEV is global. It does not prove an attack happened in Cambodia.
- Never say Cambodia was attacked. KEV is worldwide.
- Never say CamCERT is slow. 7 alerts are too few to judge.
- The 6 exploited CVEs came from joining CamCERT with KEV, not from the AI.
- CamCERT states no reuse terms: store only title, date, link and CVE IDs, and credit CamCERT.
- Never put passwords or API keys in files that are shared. Use a `.env` file.

## Build next, in this order. Test each step before the next one.
1. `docker-compose.yml` with PostgreSQL and n8n
2. Database schema
   - bronze: raw response per source, with fetch time
   - silver: `vulnerabilities` (one row per CVE), `camcert_alerts`, `camcert_alert_cves` (one alert has many CVEs), `known_exploited`, `ai_estimates`
   - gold views: Cambodia alerts with severity and exploited status, severity by month, top vendors, unscored vulnerabilities with AI estimate, days from NVD publication to CamCERT alert
   - Loads must be safe to run twice: upsert on the key, no duplicates
3. n8n workflows, exported as JSON
   - NVD: request only records changed since the last successful run, and page through the results
   - CamCERT: extract IDs with the pattern `CVE-\d{4}-\d{4,}`; skip posts that have none (many are general safety tips)
   - KEV: download and upsert the whole list
4. Load history once: NVD yearly files (see the notebook) so charts are not empty on the day
5. Dashboard: Cambodia alerts, exploited flags, severity trend, top vendors, unscored list, and a live "paste a description" box using `severity_model/`
6. Setup guide, slides, speaking parts, backup demo video

## Status
- [x] `train_severity.ipynb` written. All cells run with a tiny stand-in model on real data.
- [x] Real training finished on 24 December 2026. `severity_export.zip` holds `severity_model/` and `results/`: unzip it in this folder.
- [x] Build step 1: `docker-compose.yml` runs PostgreSQL, n8n and the model. The password is only in `.env` (teammates copy `.env.example`).
- [x] Build step 2: tables and gold views in `database/01_schema.sql`, tested with real data. AI estimates loaded (5,894).
- [x] Build step 3: three workflows in `n8n/workflows/`, all timers on (NVD every 6 hours, CamCERT daily 10:00, KEV daily 10:15). All 1,867 KEV records loaded. If a download fails or is empty, the old data stays and the run shows red in n8n under Executions.
- [x] `loaders/load_camcert_csv.py` loads `data/camcert_2026.csv` (a teammate is making the file).
- [x] Build step 4: NVD history 2023-2026 loaded with `loaders/load_nvd_history.py` on 24 December 2026. 235,625 records in bronze, no duplicates; 230,339 usable in silver. A record is replaced only by a newer version.
- [x] Build step 5: dashboard at http://localhost:8501 (Streamlit, all in `dashboard/app.py`). It shows Cambodia alerts, exploited flags, severity trend, top vendors, the unscored list and the live estimate box. It only reads the gold views and cannot change the data.
- [x] Build step 6, finished 24 December 2026: setup guide in `README.md` (tested in an empty copy, with one of the four NVD years), and in `presentation/`: `speaking_parts.md` (script, demo steps, likely questions), `demo_video.mp4` (2.5 minutes, captions, no voice) and the slides. Current slides (29 December 2026, 16 slides, 5 speakers): `slides.pdf`, to edit at https://claude.ai/artifact/3ccpUchMw7TgvsubyhoajL (private to the owner). `slides_backup.pdf` is the old deck with the old name. Still to do by the group: put the members' names on slide 1, then practise. If a slide changes, change `speaking_parts.md` too.
- In the demo box, paste a real vulnerability description: the model gives an answer even to meaningless text.
- `data/camcert_2026.csv` did not exist yet on 24 December 2026, so only the 7 alerts from the feed are loaded.
- The yearly files are in `data/nvd_history/` (66 MB, drive D). The database is about 840 MB on drive C, which had 6.4 GB free after step 4.
- The files go by the year in the CVE ID, so older IDs (such as CVE-2022-...) published in 2023 or later are missing, except those NVD changed or published since 24 November 2026. This makes early 2023 look too low (January 2023 shows only 731), so start trend charts at January 2024.
- All dashboard gold views open in 0.2 seconds or less. `gold.vulnerability_details` (every record) takes 0.7 seconds: on the dashboard, always filter it.

## Facts checked on 24 December 2026
- NVD copy, records from 2023-2026: 230,141 usable; 212,180 with a CVSS v3 severity; 199,733 after removing repeated descriptions; 6,668 with no CVSS score from anyone
- Since April 2026 NIST fully analyses only the highest-priority records, so most new ones have no NIST score. Other organisations score many of them.
- Most records without a score are recent, from August 2026 onwards (5,896 of 6,678). Do not link them to NIST's April 2026 change. Our AI gives a first estimate while they wait. About 9% of December's records have no score from anyone.
- CamCERT: 43 numbered alerts in 2026 up to 26 November. Too few to train a model. The feed holds only recent posts; the website archive has 41 pages.
- Six recent CamCERT alerts contain 35 CVE IDs. All 35 are in NVD: 10 Critical, 22 High, 3 Medium. Alerts came 2-21 days after NVD publication (median 15). Small sample, and some alerts are monthly round-ups: do not claim CamCERT is slow.
- All 36 CVE IDs in the seven loaded alerts now have a published severity: 11 Critical, 22 High, 3 Medium, 0 Low. None are missing. Only 2 scores came from NIST (both PHP); the other 34 came from the product makers, so never call them official. 6 of the 36 are in KEV (4 Critical, 1 High, 1 Medium).
- KEV: 1,867 entries. A seventh alert in the feed (CamSA26-37, Cisco) adds CVE-2026-76504, also in KEV: 6 of 36. 5 of those 35 are in it: CVE-2026-123890 (VMware vCenter), CVE-2026-104286 (FortiMail), CVE-2026-109618 and CVE-2026-109619 (PHP), CVE-2026-124194 (Microsoft Office).

## Trained model results (use these exact numbers)
| Method | Accuracy | Macro-F1 |
|---|---|---|
| Always "MEDIUM" | 0.459 | 0.157 |
| Word counting | 0.568 | 0.461 |
| Fine-tuned DistilBERT | 0.602 | 0.501 |

- Correctly recognised: LOW 20%, MEDIUM 67%, HIGH 56%, CRITICAL 72%. Weak on LOW: say so.
- Extra check on 3,000 of the test records: 94% of answers are correct or one level away; 81% of real HIGH/CRITICAL records are rated HIGH or CRITICAL.
- When confidence is 0.80 or more (34% of records) it is right 80% of the time. Show confidence on the dashboard and mark anything under 0.50 as "uncertain".
- On the 35 CVEs from six CamCERT alerts (none used for training) it got 27 right. Small sample, and 20 are similar Microsoft records.
- The training set is capped at 20,000 per class to protect the rare classes. Without that cap, word counting reached 63% accuracy on validation data but its macro-F1 fell. So compare methods only when they use the same training data, and quote both scores.
- `results/predictions_unscored.csv`: 5,886 estimates for records nobody has scored, 10 August to 23 December 2026. Load it into silver `ai_estimates`.

## NVD usage limits (official docs, checked 24 December 2026: nvd.nist.gov/developers/start-here and /vulnerabilities)
| NVD's rule | Our workflow |
|---|---|
| At most 5 requests in 30 seconds without an API key | One request at a time, 10 seconds between pages, at most 3 tries per page |
| Wait 6 seconds between requests (advice) | 10 seconds between pages; 5 seconds before a retry, the longest n8n allows |
| Automated updates at most once every 2 hours | Every 6 hours. Do not click "Execute workflow" again and again |
| Ask only for records changed since last time | Yes, with a 2-hour overlap |
| At most 120 days per request | At most 119 days |
| At most 2,000 records per page | Uses the default, 2,000 |
| Show this notice: "This product uses data from the NVD API but is not endorsed or certified by the NVD." | In the README and at the bottom of the dashboard |