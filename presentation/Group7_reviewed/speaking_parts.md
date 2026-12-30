# CyberWatch Cambodia • Group 7 rehearsal guide

[PowerPoint](CyberWatch_Cambodia_Group7.pptx) · [Matching PDF](CyberWatch_Cambodia_Group7.pdf) · [Existing backup video](../demo_video.mp4)

Aim to finish in **12 minutes**, including 2 minutes 30 seconds for the demo. This leaves 3 minutes before the 15-minute limit. Each speaker's time includes their handoff. Use the clock in Presenter View. The slides advance manually.

| Time | Speaker | Slides | Topic |
|---|---|---|---|
| 0:00–2:00 | TEK Chansetha | 1–3 | Research question and three sources |
| 2:00–4:20 | TANG Nakry | 4–6 | Architecture, n8n and PostgreSQL |
| 4:20–6:30 | TAK Toek | 7–9 | Six matches, Office example and unscored records |
| 6:30–8:50 | SOK Sana | 10–12 | DistilBERT, comparison and limitations |
| 8:50–12:00 | SRENG Sopheakanha | 13–14 | Live dashboard, AI estimate and conclusion |

## Before presenting

1. Open Docker Desktop 15 minutes early. In the project folder, run `docker compose up -d` and check the services with `docker compose ps`.
2. Open [the dashboard](http://localhost:8501). Try the English description below once to warm up the model. Reset the filter and return to the top. Keep the description on the clipboard.
3. Open the PowerPoint in Presenter View. Check the projector, silence notifications, and pre-open the existing captioned video, paused at the beginning.
4. Rehearse switching between the slides, browser and video. Use the 24 December 2026 snapshot for the analysis and closing. Slide 13 shows 30 December. Read the live totals as they appear, even if they have changed again.

### Demo text from CVE-2026-97970

In the Linux kernel, the following vulnerability has been resolved: watchdog: msc313e: Avoid division by zero clk_get_rate() could return 0. Avoid a division by zero panic.

### Backup video cues

The recording shows the 24 December snapshot and an earlier dashboard layout. The times below are reference points within the video.

| Video time | What to point out |
|---|---|
| 0:42 | n8n stops an unsuccessful download and protects existing data |
| 0:54 and 1:06 | Dashboard totals and the six KEV matches |
| 1:18 and 1:30 | Worldwide severity trend and top vendors |
| 1:42 | Unscored CVEs, AI estimates and confidence |
| 1:54 and 2:06 | Live AI box and the result for the recorded example |

### If the demo fails

If the dashboard is unavailable at the start, say “We recorded the same workflow as a backup.” Play the existing 2 minute 27 second video in place of the live demo. Return to slide 14 as soon as it ends. If the demo fails partway through, use the six rows on slide 13 to explain the KEV filter. The Medium Office example is on slide 8. Skip the full replay and finish with slide 14.

If you are running late, skip the trend and vendor charts. At 14:00, go directly to the conclusion. Keep at least 40 seconds for the closing remarks.

## Slide scripts

### Slide 1 — CyberWatch Cambodia

**TEK Chansetha   |   0:00 to 0:20   |   0:20**

Good morning. We’re Group 7. Imagine you manage a university computer lab. You have one maintenance window and a long list of software warnings. How do you choose what to check first? We built CyberWatch Cambodia to help answer that question.

*Presenter cue*

Start the clock. Introduce the team together, without reading the student IDs.

### Slide 2 — Which vulnerabilities come first?

**TEK Chansetha   |   0:20 to 1:05   |   0:45**

CamCERT is Cambodia’s national computer emergency response team. We looked at seven recent alerts that named specific software vulnerabilities. We counted each vulnerability once, even when more than one alert mentioned it. Each circle represents one of the 36 we found. The 33 solid circles are High or Critical. If we use severity alone, almost everything looks urgent. We wanted a second piece of evidence. Which of these vulnerabilities have attackers already used somewhere in the world?

*Presenter cue*

Point to the three open circles. One of these will return later.

### Slide 3 — Three sources share one CVE ID

**TEK Chansetha   |   1:05 to 2:00   |   0:55**

CamCERT identifies software in Cambodia’s alerts. The National Vulnerability Database, or NVD, supplies descriptions and published severity scores. CISA’s Known Exploited Vulnerabilities catalog, or KEV, records exploitation worldwide. A CVE ID identifies the same vulnerability across all three sources. These sources publish records periodically. They don’t send us a real-time stream of events, so we check for updates on a schedule. We check NVD every six hours to stay within its update limits. We check CamCERT and KEV each morning, using Phnom Penh time. Nakry will show how the records connect.

*Presenter cue*

Hand over to TANG Nakry at 2:00.

### Slide 4 — System architecture

**TANG Nakry   |   2:00 to 2:45   |   0:45**

ETL means extract, transform and load. Follow the top row. n8n collects data from three sources and loads it into PostgreSQL. SQL cleans the records and joins them by CVE ID. Streamlit displays the results. Below, n8n asks the model to estimate severity for unscored records after each NVD update. The model saves its estimates in PostgreSQL. Our database fit on one laptop, so n8n and PostgreSQL handled the work without a distributed processing system. Docker Compose starts all four services.

*Presenter cue*

Trace the main flow first, then the AI branch.

If asked about PySpark, explain this in your own words. n8n schedules API calls, handles retries and requests one page at a time. PostgreSQL cleans and joins the records. Our database was about 840 MB and fit on one laptop, so we had no need to distribute the work across machines with PySpark.

### Slide 5 — How n8n keeps NVD up to date

**TANG Nakry   |   2:45 to 3:35   |   0:50**

There are three things to follow in this workflow. First, every six hours we request changes since the last successful run. A two-hour overlap helps catch late updates. Second, the loop waits ten seconds between pages until we have all the results. Third, if a CVE appears again, the database keeps the newer version. If a download fails after retries, n8n stops the run and shows the error. The failed download leaves the previous records intact. The next run can catch up.

*Presenter cue*

Point to the three captions below the workflow. Trace the loop above “More pages?” without reading each node or starting a new collection.

### Slide 6 — From raw data to dashboard views

**TANG Nakry   |   3:35 to 4:20   |   0:45**

Bronze keeps the original NVD records so we can repeat the cleaning step. Silver keeps about 230 thousand usable CVEs after we filter out rejected entries and short descriptions. On 24 December, Silver also held 1,867 KEV entries, seven CamCERT alerts and separate AI estimates. One alert can name many CVEs, so a linking table records each alert and CVE pair. The eight Gold views use the CVE ID to combine these records for the dashboard. Toek will show what we found.

*Presenter cue*

Point to Silver. The two large record counts describe NVD alone. Hand over to TAK Toek at 4:20.

### Slide 7 — Six CVEs appear in CISA KEV

**TAK Toek   |   4:20 to 5:10   |   0:50**

Read the rows by published severity. We have eleven Critical, twenty-two High, three Medium and zero Low. The filled circles now show a different measure. They mark CVE IDs that also appear in the CISA catalog. There are four Critical matches, one High and one Medium. That gives us six vulnerabilities with evidence of exploitation somewhere in the world. We found them by matching records, and all 36 already had published severity scores. We cannot infer that an attack occurred in Cambodia. Let’s look at that single Medium match.

*Presenter cue*

Point to the filled circle in the Medium row.

### Slide 8 — Why a Medium rating can matter

**TAK Toek   |   5:10 to 5:52   |   0:42**

Consider this Microsoft Office vulnerability. Its published severity is six point five out of ten. That puts it in the Medium category, below all 33 High and Critical records. A team that checked only those top two levels would skip it. But the same ID appears in KEV. Severity describes the potential impact. KEV gives us evidence of actual use somewhere in the world. A team using affected software has a reason to check this case early.

*Presenter cue*

Pause briefly after showing the score.

### Slide 9 — What if a CVE has no score?

**TAK Toek   |   5:52 to 6:30   |   0:38**

So where does AI help? We looked beyond the seven alerts to the worldwide NVD data. Some records contain a description while they are still waiting for a published score. In our saved export, we produced 5,886 estimates for records like these. That number describes our export and may differ from the live database. The estimate gives a reviewer a starting point while the published score is missing. Sana will explain how we trained and tested the model.

*Presenter cue*

Hand over to SOK Sana at 6:30.

### Slide 10 — How we trained DistilBERT

**SOK Sana   |   6:30 to 7:20   |   0:50**

We started with DistilBERT, a language model pretrained on a large collection of text. We fine-tuned it to classify an English description as Low, Medium, High or Critical. The training examples came from NVD records with published CVSS version three labels. We removed repeated descriptions before splitting the data. We also limited each class to twenty thousand training examples so common labels did not dominate. We trained on older records, used October to check our choices and saved records from November onward for testing. That simulates seeing new descriptions as they arrive.

*Presenter cue*

Explain the time split before showing the comparison.

### Slide 11 — How accurate was the model?

**SOK Sana   |   7:20 to 8:05   |   0:45**

First, a method that always guesses Medium gets almost 46 percent correct. A word-counting model reaches 56.8 percent. DistilBERT reaches 60.2 percent, an improvement of 3.4 percentage points over word counting. Accuracy alone can hide mistakes on rare labels. We also report macro-F1, which calculates an F1 score for each class and averages the four equally. DistilBERT scores highest on that measure as well. The gain is useful, but we still need to know where the model makes mistakes.

*Presenter cue*

Use the two bottom rows to compare the models.

### Slide 12 — The model misses most Low cases

**SOK Sana   |   8:05 to 8:50   |   0:45**

Each bar starts with records that really belong to that level. For every hundred Critical records, the model correctly recognizes about seventy-two. For Low records, it recognizes only twenty. That is the biggest weakness. We show confidence beside every AI estimate, and the dashboard marks anything below fifty percent as uncertain. Even a confident estimate can be wrong. A reviewer still needs to check important cases. Sopheakanha will show how the dashboard keeps published scores, KEV evidence and estimates separate.

*Presenter cue*

Hand over to SRENG Sopheakanha at 8:50.

### Slide 13 — Live dashboard demo

**SRENG Sopheakanha   |   8:50 to 11:20   |   2:30**

Our analysis used the 24 December snapshot. On 30 December, we saw eight alerts and 50 CVEs. Six still matched KEV, but the IDs had changed. Let’s check the current dashboard. I’ll switch on “Only those used by attackers” and compare a published severity with the KEV flag on the same row.

The trend chart counts worldwide NVD publications by month. The vendor chart counts new CVEs over the last 30 days. A high count alone cannot tell us whether a vendor’s software is less safe.

Here are records without published scores. I’ll paste a real description and click “Estimate severity.” The model returns a class and confidence. A person should check the estimate.

*Presenter cue*

8:50–9:25  Read the current totals, filter and pick a visible row. The Office example belongs to slide 8.
9:25–9:55  Show the severity trend and top vendors.
9:55–10:20  Point out confidence in the unscored list.
10:20–11:20  Paste this description, read the result and return to slide 14.

In the Linux kernel, the following vulnerability has been resolved: watchdog: msc313e: Avoid division by zero clk_get_rate() could return 0. Avoid a division by zero panic.

If the dashboard fails at the start, play demo_video.mp4 (2:27) from the 24 December snapshot. For a late failure, use the screenshot and move on.

### Slide 14 — Check the six KEV matches first

**SRENG Sopheakanha   |   11:20 to 12:00   |   0:40**

Returning to our 24 December sample, seven CamCERT alerts named 36 vulnerabilities. Thirty-three were High or Critical. Six appeared in the global KEV catalog, including one Medium case. If your team uses the affected software, start by reviewing those six. Seven alerts are a small sample, and KEV cannot tell us where an attack occurred. When a score is missing, the AI offers a first estimate for a person to check. Thank you. We welcome your questions.

*Presenter cue*

Finish at 12:00. The remaining three minutes allow for delays and questions.

## Questions the teacher may ask
Every member should be able to answer all of these.

**Why use scheduled collection?**
The three sources publish records that you check from time to time. They do not send live events. NVD also asks automated programs to update at most once every 2 hours, and we use 6.

**Why did you choose n8n and PostgreSQL over PySpark?**
n8n schedules API calls, handles retries and requests one page at a time. PostgreSQL cleans and joins the records. Our database was about 840 MB and fit on one laptop, so we had no need to distribute the work across machines with PySpark.

**Where is the ETL?**
Extract: n8n downloads from the three sources. Transform: PostgreSQL cleans the records from bronze to silver. Load: the results are saved in tables, and gold prepares the answers.

**Why bronze, silver and gold?**
Bronze keeps the original data. If our cleaning rule is wrong, we fix it and rebuild without downloading again.

**How do you avoid duplicates?**
Each record has a key, the CVE ID. If the ID is already there, the database updates the record. We loaded everything twice to check: no duplicates.

**What happens if a download fails?**
n8n tries again. If it still fails, it stops and shows the error in red. The old data stays, and the next run starts from the last one that finished.

**Did you build the AI yourselves?**
No. We took an existing model, DistilBERT, and trained it on NVD descriptions. This is fine-tuning.

**Did your AI help with the 36 Cambodian vulnerabilities?**
No, all 36 already had a published score. The AI is for new records nobody has scored yet. If CamCERT warns about one of those, we can estimate it straight away.

**Who gives the severity scores?**
Usually the company that makes the product, and sometimes NIST. We use NIST's score if there is one, and the other published score if not.

**Why DistilBERT?**
It is a smaller, faster version of BERT. It can answer on a normal laptop without a graphics card.

**Is 60% good?**
It is better than always saying Medium (46%) and counting words (57%), but it is not good enough to decide alone. That is why we show the confidence and call it an estimate. 94% of answers are correct or one level away.

**Why is it weak on Low?**
Low is rare, so the model saw fewer examples, and Low and Medium descriptions often look alike. It finds only 20% of Low records.

**What is macro-F1?**
A score for each level, then the average of the four. It shows if a model ignores a rare level. Always saying Medium gets only 0.157.

**Did the model see the test records during training?**
No. We trained on older records and tested on newer ones, published from November 2026, as in real life. We also removed repeated descriptions first.

**Is Cambodia being attacked with these 6 vulnerabilities?**
We cannot say. The KEV list is worldwide. It proves that attackers have used them somewhere, not in Cambodia.

**Is CamCERT slow?**
We do not claim that. In our data, alerts came 2 to 21 days after NVD published the record. But the sample is small, and some alerts are monthly summaries.

**Why did the 24 December analysis include only seven alerts?**
The CamCERT feed shows only recent posts, and we keep only posts that name a CVE ID. A file with older 2026 alerts can be loaded.

**Why did the number of vulnerabilities rise so much in 2026?**
We can show that it rose, but our data does not explain why. More published records does not mean more attacks.

**May you use this data?**
NVD and CISA data are public, and we show the notice that NVD asks for. CamCERT gives no reuse terms, so we keep only the title, date, link and CVE IDs, and we credit CamCERT.
