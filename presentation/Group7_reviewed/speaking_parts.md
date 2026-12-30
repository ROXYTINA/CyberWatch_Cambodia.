# CyberWatch Cambodia • Group 7 rehearsal guide

[PowerPoint](CyberWatch_Cambodia_Group7.pptx) · [Slide PDF](CyberWatch_Cambodia_Group7.pdf) · [Printable speaker cards](speaker_cards.pdf) · [Backup video](../demo_video.mp4)

Aim to finish in **12 minutes**, including 2 minutes 30 seconds for the demo. This leaves 3 minutes before the 15-minute limit. Each speaker's time includes their handoff. Use the clock in Presenter View. The slides advance manually.

| Time | Speaker | Slides | Topic |
|---|---|---|---|
| 0:00–2:00 | TEK Chansetha | 1–3 | Research question and three sources |
| 2:00–4:20 | TANG Nakry | 4–6 | Project flow, n8n and PostgreSQL |
| 4:20–6:30 | TAK Toek | 7–9 | Six matches, Office example and unscored records |
| 6:30–8:50 | SOK Sana | 10–12 | DistilBERT, comparison and limitations |
| 8:50–12:00 | SRENG Sopheakanha | 13–14 | Live dashboard, AI estimate and conclusion |

## Before presenting

1. Open Docker Desktop 15 minutes early. In the project folder, run `docker compose up -d` and check the services with `docker compose ps`.
2. Open [the dashboard](http://localhost:8501). Try the English description below once to warm up the model. Reset the filter and return to the top. Keep the description on the clipboard.
3. Open the PowerPoint in Presenter View. Start at 125% browser zoom on the projector. Adjust until the severity, AI estimate and exploitation flag fit together. Silence notifications and pause the captioned video at the beginning.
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

### Time checks

- At **9:25**, if the filter is still unfinished, skip the charts. Go straight to the unscored list and live estimate.
- Aim to start the prediction by **10:20** and return to slide 14 by **11:20**.
- If a delay pushes the clock to **13:30**, stop the demo and close immediately. The conclusion takes about 40 seconds.

## Slide scripts

### Slide 1 — CyberWatch Cambodia

**TEK Chansetha   |   0:00 to 0:20   |   0:20**

Imagine you manage a university computer lab. You have one hour for maintenance and a long list of software warnings. What do you check first? We’re Group 7, and that question led us to build CyberWatch Cambodia.

*Presenter cue*

Start the clock. Pause after the question. Let the audience read the names.

### Slide 2 — Which vulnerabilities come first?

**TEK Chansetha   |   0:20 to 1:05   |   0:45**

CamCERT is Cambodia’s national computer emergency response team. On 24 December, we looked at seven of its alerts and counted 36 distinct software vulnerabilities. Each circle stands for one. The 33 filled circles are High or Critical. If we use severity alone, almost everything looks urgent. Look at the three open circles. Would you leave all three until later? To answer that, we checked which vulnerabilities attackers had already used somewhere in the world.

*Presenter cue*

Point to the three open circles. One of these will return later.

### Slide 3 — Three sources, one CVE ID

**TEK Chansetha   |   1:05 to 2:00   |   0:55**

We need three sources to answer that question. CamCERT tells us what Cambodia was warned about. The National Vulnerability Database, or NVD, gives us descriptions and published severity scores. CISA’s Known Exploited Vulnerabilities catalog, or KEV, records exploitation worldwide. The same CVE ID identifies a vulnerability across all three sources. They publish updates periodically, so we check on a schedule. We check NVD every six hours and the other two each morning, in Phnom Penh time. Nakry will follow one CVE through the system.

*Presenter cue*

Hand over to TANG Nakry at 2:00.

### Slide 4 — From alert to dashboard

**TANG Nakry   |   2:00 to 2:45   |   0:45**

Imagine a CamCERT alert lists a CVE ID. Follow it across the top. n8n collects the alert and loads it into PostgreSQL. SQL cleans the data and matches that ID to NVD and KEV. Streamlit displays the published severity and the KEV flag side by side. That’s our ETL process, short for extract, transform and load. The lower branch handles missing scores. After an NVD update, n8n asks DistilBERT for estimates and the model saves them separately.

*Presenter cue*

Trace the top row, then the two-way arrow between PostgreSQL and the model. All four services run on one laptop through Docker Compose.

If asked about PySpark, explain that n8n schedules requests and retries. PostgreSQL handles the joins. The database was about 840 MB and fit on one laptop.

### Slide 5 — How n8n keeps NVD up to date

**TANG Nakry   |   2:45 to 3:35   |   0:50**

Every six hours, n8n asks NVD what changed since our last successful run. We overlap by two hours to catch late updates. Now follow this loop. We fetch a page and save it in Bronze. If there’s another page, we wait ten seconds and repeat. The same ID can appear again, so we keep only the newer version. If a download still fails after retries, n8n shows the error. The next run can catch up from the last successful run.

*Presenter cue*

Trace the loop from “Get page from NVD” to “More pages?” and back through the wait step. Use the slide. Leave the scheduled workflow running on its timer.

### Slide 6 — From raw data to dashboard views

**TANG Nakry   |   3:35 to 4:20   |   0:45**

Bronze keeps the original NVD records so we can repeat the cleaning step. Silver keeps one row per usable vulnerability, about 230 thousand in total. On 24 December, Silver also held 1,867 KEV entries, seven CamCERT alerts and separate AI estimates. One alert can mention many CVEs, so a linking table stores each alert and CVE pair. Gold provides eight saved queries for the dashboard. Toek will show what we found when we joined those records by CVE ID.

*Presenter cue*

Point to Silver. The two large record counts describe NVD alone. Hand over to TAK Toek at 4:20.

### Slide 7 — Six CVEs appear in CISA KEV

**TAK Toek   |   4:20 to 5:10   |   0:50**

Remember those three open circles? They’re in the Medium row here. This time a filled circle means the CVE ID also appears in KEV. Four Critical, one High and one Medium add up to six matches. We found them by joining the records. All 36 already had published scores, so we didn’t need AI for this result. KEV covers the world and can’t tell us where an attack happened. Let’s look at that one Medium match.

*Presenter cue*

Point to the filled circle in the Medium row.

### Slide 8 — Why a Medium rating can matter

**TAK Toek   |   5:10 to 5:52   |   0:42**

Here’s the Microsoft Office case. Its published score is six point five out of ten. That puts it below all 33 High and Critical vulnerabilities. If our lab checked only those two levels, we’d miss this one. Yet its CVE ID appears in KEV. Severity tells us how bad the impact could be. KEV tells us attackers have already used it somewhere. If the lab runs an affected version, we’d check it early.

*Presenter cue*

Pause briefly after showing the score.

### Slide 9 — What if a CVE has no score?

**TAK Toek   |   5:52 to 6:30   |   0:38**

So where does AI help? Beyond those seven alerts, NVD has descriptions that still lack a published score. We used the English text to estimate a severity level for 5,886 such records in our saved export. The dashboard labels each one as an AI estimate and shows confidence so a reviewer can decide what to check. Sana will explain how we tested those estimates.

*Presenter cue*

Hand over to SOK Sana at 6:30.

### Slide 10 — How we trained DistilBERT

**SOK Sana   |   6:30 to 7:20   |   0:50**

We started with DistilBERT, a pretrained language model. We fine-tuned it to read an English description and predict Low, Medium, High or Critical. Our labels came from published CVSS version three scores. We removed repeated descriptions before splitting the data. We trained on records from before October 2026 and capped each class at twenty thousand examples to limit the influence of common labels. We used October for validation and tested on records from November onward. That’s closer to seeing new descriptions as they arrive.

*Presenter cue*

Explain the time split before showing the comparison.

### Slide 11 — How accurate was the model?

**SOK Sana   |   7:20 to 8:05   |   0:45**

All three methods saw the same test records. The notebook limits that sample to ten thousand. Always guessing Medium gets 45.9 percent right. Word counting reaches 56.8 percent. DistilBERT reaches 60.2 percent, a gain of 3.4 percentage points. Accuracy can hide mistakes on rare labels, so we also compare macro-F1. It gives all four levels equal weight. DistilBERT leads there too, at 0.501. Let’s see which cases it still misses.

*Presenter cue*

Point to the two bottom rows. The notebook sets a limit of 10,000. The saved comparison reports the scores without the exact test count. The separate 3,000-record check answers a different question.

### Slide 12 — The model misses most Low cases

**SOK Sana   |   8:05 to 8:50   |   0:45**

Start with a hundred records that really are Critical. The model gets about seventy-two right. Now start with a hundred Low records. It gets just twenty right. That’s our biggest weakness. The dashboard shows confidence and marks an AI estimate as uncertain below fifty percent. Even a confident estimate can be wrong, so a person should check important cases. Sopheakanha will show where to find the published score, the KEV flag and the AI estimate.

*Presenter cue*

Hand over to SRENG Sopheakanha at 8:50.

### Slide 13 — Live dashboard demo

**SRENG Sopheakanha   |   8:50 to 11:20   |   2:30**

On 30 December, six of 50 CVEs matched KEV. The list changed. All six were Critical. Let’s check today’s dashboard.

I’ll filter for KEV matches. Here’s the published severity. The KEV flag shows known exploitation worldwide. Since we have a score, the AI column says “Not needed.”

The trend counts worldwide NVD publications by month. The vendor chart counts new CVEs in the last 30 days. A higher count alone can’t tell us whether a product is less safe.

Here are records without a published score. Each AI estimate comes with confidence. I’ll paste a real description and click “Estimate severity.” Let’s read the predicted level and the confidence together.

*Presenter cue*

8:50–9:25  Read the live totals. Turn on “Only those used by attackers” and pick a scored row. If none appears, use the first row on slide 13. The Medium Office case belongs to 24 December.
9:25–9:55  Show the trend and top vendors. If behind, skip these charts.
9:55–10:20  Point out the confidence column in the unscored list.
10:20–11:20  Paste the text below, read the actual result and return to slide 14.

In the Linux kernel, the following vulnerability has been resolved: watchdog: msc313e: Avoid division by zero clk_get_rate() could return 0. Avoid a division by zero panic.

Below 50% confidence, say “The dashboard marks this estimate as uncertain. A person should check the description before acting.”

For a surprising result, say “The model only sees the description. I’d check the product details and the published assessment when it becomes available.”

If the dashboard fails at the start, play the 2:27 backup from 24 December. If it fails later, use the table on this slide. At 13:30, move straight to the conclusion.

### Slide 14 — Check the six KEV matches first

**SRENG Sopheakanha   |   11:20 to 12:00   |   0:40**

Back to our computer lab. Which warnings would we check first? On 24 December, seven CamCERT alerts named 36 vulnerabilities. Six matched KEV, including the Medium Office case. We’d check which of those six affect software in our lab and start there. Seven alerts are a small sample, and KEV cannot tell us where an attack occurred. If a score is missing, a person should review the AI estimate. Thank you. What questions do you have?

*Presenter cue*

Finish at 12:00. The remaining three minutes allow for delays and questions.

## Questions the teacher may ask
Every member should be able to answer all of these.

**Why use scheduled collection?**
The three sources publish records that you check from time to time. They do not send live events. NVD also asks automated programs to update at most once every 2 hours, and we use 6.

**Why did you choose n8n and PostgreSQL over PySpark?**
n8n schedules API calls, handles retries and requests one page at a time. PostgreSQL cleans and joins the records. Our database was about 840 MB and fit on one laptop, so we had no need to distribute the work across machines with PySpark.

**Where is the ETL?**
n8n extracts records from three sources and loads them into Bronze. PostgreSQL transforms them into clean Silver tables. Gold views combine those tables for the dashboard.

**Why bronze, silver and gold?**
Bronze keeps the original data. If our cleaning rule is wrong, we fix it and rebuild without downloading again.

**How do you avoid duplicates?**
Each vulnerability has a unique CVE ID. We update it only when a newer NVD record arrives. Each alert and CVE pair also has a unique key.

**What happens if a download fails?**
n8n tries again. If it still fails, it stops and shows the error in red. The old data stays, and the next run starts from the last one that finished.

**Did you build the AI yourselves?**
No. We took an existing model, DistilBERT, and trained it on NVD descriptions. This is fine-tuning.

**Did AI identify the six KEV matches?**
We matched CVE IDs from CamCERT and KEV. All 36 vulnerabilities already had a published score. The AI is for new records nobody has scored yet. If CamCERT warns about one of those, we can estimate it straight away.

**Who gives the severity scores?**
Usually the company that makes the product, and sometimes NIST. We use NIST's score if there is one, and the other published score if not.

**Why DistilBERT?**
It is a smaller, faster version of BERT. It can answer on a normal laptop without a graphics card.

**How many records did you test on?**
The notebook samples up to 10,000 distinct descriptions published from November 2026 onward. All three methods use the same sample. The saved results omit the exact count. The 3,000 records were a separate check on errors within one severity level.

**Why are there six KEV matches on both dates?**
We joined the CVE IDs in each snapshot with KEV. On 24 December, six of 36 matched, including the Medium Office case. On 30 December, six of 50 matched and all six were Critical. The two lists overlap, but their membership changed.

**Is 60% good?**
It is better than always saying Medium (46%) and counting words (57%), but it is not good enough to decide alone. That is why we show the confidence and call it an estimate. In a separate check on 3,000 test records, 94% of answers were correct or one level away.

**Why is it weak on Low?**
Low is rare, so the model saw fewer examples, and Low and Medium descriptions often look alike. It finds only 20% of Low records.

**What is macro-F1?**
A score for each level, then the average of the four. It shows if a model ignores a rare level. Always saying Medium gets only 0.157.

**Did the model see the test records during training?**
No. We trained on older records and tested on newer ones, published from November 2026, as in real life. We also removed repeated descriptions first.

**Is Cambodia being attacked with these 6 vulnerabilities?**
We cannot say. The KEV list is worldwide. It records use somewhere in the world. It cannot tell us where an attack happened.

**Is CamCERT slow?**
We do not claim that. In our data, alerts came 2 to 21 days after NVD published the record. But the sample is small, and some alerts are monthly summaries.

**Why did the 24 December analysis include only seven alerts?**
The CamCERT feed shows only recent posts, and we keep only posts that name a CVE ID. A file with older 2026 alerts can be loaded.

**Why did the number of vulnerabilities rise so much in 2026?**
We can show that it rose, but our data does not explain why. More published records does not mean more attacks.

**May you use this data?**
NVD and CISA data are public, and we show the notice that NVD asks for. CamCERT gives no reuse terms, so we keep only the title, date, link and CVE IDs, and we credit CamCERT.
