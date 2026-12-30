# CyberWatch Cambodia • Group 7 rehearsal guide

[PowerPoint](CyberWatch_Cambodia_Group7.pptx) · [Matching PDF](CyberWatch_Cambodia_Group7.pdf) · [Existing backup video](demo_video.mp4)

For the [reviewed deck](Group7_reviewed/speaking_parts.md) or the [16-slide PDF](speaking_parts_16_slides.md), use the corresponding rehearsal guide.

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
4. Rehearse switching between the slides, browser and video. If the live totals change, explain that the slides show the 24 December 2026 snapshot.

### Demo text from CVE-2026-97970

In the Linux kernel, the following vulnerability has been resolved: watchdog: msc313e: Avoid division by zero clk_get_rate() could return 0. Avoid a division by zero panic.

### If the demo fails

If the dashboard is unavailable at the start, say “We recorded the same workflow as a backup.” Play the existing 2 minute 27 second video in place of the live demo. Return to slide 14 as soon as it ends. If the demo fails partway through, point to the six rows on slide 13 and explain the Medium example. Skip the full replay and finish with slide 14.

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

CamCERT tells us which software appears in Cambodia’s alerts. The National Vulnerability Database, or NVD, supplies descriptions and published severity scores. CISA’s Known Exploited Vulnerabilities catalog, or KEV, records evidence of exploitation worldwide. A CVE ID is a common identifier for one vulnerability. We use that ID to match a warning to its severity and its KEV entry. We check NVD every six hours and the other two sources daily, in Phnom Penh time. Scheduled checks fit how the sources publish updates. Nakry will show how we connect them.

*Presenter cue*

Hand over to TANG Nakry at 2:00.

### Slide 4 — System architecture

**TANG Nakry   |   2:00 to 2:45   |   0:45**

ETL stands for extract, transform and load. Follow the top row from left to right. n8n extracts data from the three sources and loads it into PostgreSQL. SQL cleans the records and joins them by CVE ID. Streamlit reads the results and displays them. Now look at the lower branch. After an NVD update, n8n asks our model service for estimates. The service reads unscored records and writes its estimates back to the database. Docker Compose starts all four services on one laptop.

*Presenter cue*

Trace the main flow first, then the AI branch.

### Slide 5 — How n8n keeps NVD up to date

**TANG Nakry   |   2:45 to 3:35   |   0:50**

Here is our NVD workflow after a successful run. A timer starts it every six hours. We request records changed since the last successful run, with a two-hour overlap so we can catch late updates. If there are more pages, the workflow waits ten seconds and continues. An overlap can return the same CVE again. The database checks the ID and accepts only a newer version. If a download fails, n8n records the error and we keep the previous data. The next successful run can catch up.

*Presenter cue*

Point to the loop above “More pages?”. Use the screenshot here. There is no need to start a fresh collection.

### Slide 6 — From raw data to dashboard views

**TANG Nakry   |   3:35 to 4:20   |   0:45**

We loaded four years of NVD history, covering CVE IDs from 2023 through 2026. Bronze keeps the original NVD data so we can repeat the cleaning step. Silver keeps about 230 thousand usable vulnerabilities after filtering rejected entries and short descriptions. A separate table connects each CamCERT alert to its CVE IDs, because one alert may mention many vulnerabilities. Gold has eight views. These are saved queries that give the dashboard its answers. Toek will show what those joins revealed.

*Presenter cue*

Hand over to TAK Toek at 4:20.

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

These are the current dashboard totals. Our slides use the 24 December snapshot, so the numbers can change after an update. I’ll switch on “Only those used by attackers.” Look at the Microsoft Office row. The severity is Medium and the KEV flag says Yes. The published score is already there, so the AI estimate says “Not needed.”

Further down, the trend chart covers worldwide NVD publications. The vendor chart counts newly published vulnerabilities. Here are records that still have no score. I’ll paste a real description and click “Estimate severity.” The dashboard shows the predicted class and its confidence. This is a provisional estimate for a person to review.

*Presenter cue*

8:50–9:35  Switch to the open browser, filter and find CVE-2026-124194.
9:35–10:00  Show the trend and unscored list. Skip the charts if behind.
10:00–11:20  Paste the text below, read the actual output, then return to slide 14.

In the Linux kernel, the following vulnerability has been resolved: watchdog: msc313e: Avoid division by zero clk_get_rate() could return 0. Avoid a division by zero panic.

If the dashboard fails at the start, switch to the pre-opened demo_video.mp4 (2:27). For a late failure, use the screenshot and move on. Do not restart the full recording.

### Slide 14 — Check the six KEV matches first

**SRENG Sopheakanha   |   11:20 to 12:00   |   0:40**

Our seven CamCERT alerts named 36 vulnerabilities. Thirty-three had a High or Critical rating, but six appeared in the global KEV catalog, including one Medium case. For systems running the affected software, those six are a practical place to start the review. Seven alerts are a small sample, and KEV cannot tell us where an attack occurred. When a score is missing, the AI can offer a first estimate for a person to check. Thank you. We welcome your questions.

*Presenter cue*

Finish at 12:00. The remaining three minutes allow for delays and questions.

## Questions the teacher may ask
Every member should be able to answer all of these.

**Why scheduled collection and not real time?**
The three sources publish records that you check from time to time. They do not send live events. NVD also asks automated programs to update at most once every 2 hours, and we use 6.

**What is the difference between logical and physical architecture?**
Logical shows the job of each part, such as "collect the data". Physical shows the real thing that does it and where it runs, such as n8n in Docker on our laptop.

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

**Why only 7 alerts?**
The CamCERT feed shows only recent posts, and we keep only posts that name a CVE ID. A file with older 2026 alerts can be loaded.

**Why did the number of vulnerabilities rise so much in 2026?**
We can show that it rose, but our data does not explain why. More published records does not mean more attacks.

**May you use this data?**
NVD and CISA data are public, and we show the notice that NVD asks for. CamCERT gives no reuse terms, so we keep only the title, date, link and CVE IDs, and we credit CamCERT.
