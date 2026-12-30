# Speaking parts for [slides.pdf](slides.pdf) (16 slides)

About 12 minutes, with the demo. The same words are in the notes under each slide.
Use your own words if they feel more natural, but keep the numbers exactly.

## Who says what
| Speaker | Slides | Topic |
|---|---|---|
| 1 | 1-4 | Question, sources, logical architecture |
| 2 | 5-8 | Physical architecture, flowchart, n8n, database layers |
| 3 | 9-11 | What we found |
| 4 | 12-13 | AI model |
| 5 | 14-16 | Live demo, limits, conclusion |

**4 people:** speaker 4 also takes slide 14, and speaker 1 takes slides 15-16. **3 people:** speaker 2 also takes speaker 3's slides.

## Before you start (15 minutes earlier)
1. Plug in the laptop. Turn off sleep and notifications.
2. Open Docker Desktop, then run `docker compose up -d` in the project folder. Wait two minutes.
3. Open http://localhost:8501. Try the AI box once, so the model is warm.
4. Open the slides, and open `demo_video.mp4` in a second window.
5. Check that the numbers on the dashboard still match the slides. If CamCERT published a new alert, say:
   "Our slides show 24 December. The dashboard is newer, because it updates by itself."

**If the live demo fails:** do not try to repair it. Say "We recorded it as a backup", and play the video.

## The script

### Slide 1: Title (Speaker 1)
Good afternoon, teacher and everyone. Our project is CyberWatch Cambodia: Cambodia cybersecurity advisory monitoring and analytics, using automated ETL and AI. ETL means extract, transform and load: we collect data, clean it, and store it, without doing it by hand.

### Slide 2: Our question (Speaker 1)
CamCERT is Cambodia’s national computer emergency response team. It publishes warnings in Khmer. We asked three questions. Which vulnerabilities is Cambodia being warned about? How severe are they? And are attackers already using them? In seven recent alerts we found 36 vulnerabilities, and 33 of them are Critical or High. If almost everything is urgent, severity alone cannot tell us what to fix first. But only 6 are known to be used by attackers. That is a much better starting point.

### Slide 3: Our three sources (Speaker 1)
We use three online sources. CamCERT tells us what Cambodia was warned about. NVD, the American national vulnerability database, gives the description and the severity. CISA KEV is a list of vulnerabilities that attackers have really used. Every vulnerability has one ID, called a CVE ID, so we can join the three sources. We chose scheduled collection, not real time, because these sites publish records that you check from time to time. They are not a live stream.

### Slide 4: Logical architecture (Speaker 1)
This is our logical architecture. It shows the job of each part. First, three sources. Second, collection: it starts on a timer and checks that each download is complete. Third, the warehouse, with three layers: bronze is raw, silver is clean, and gold joins the answers. Fourth, the AI estimates a severity when nobody has given a score. Last, the dashboard shows the answers. Next, my teammate will show where these parts run.

### Slide 5: Physical architecture (Speaker 2)
This is the physical architecture. It shows where each part really runs. Everything is on one laptop. Docker runs four containers: n8n collects, PostgreSQL stores, DistilBERT estimates, and Streamlit shows the dashboard. Only n8n downloads from the internet. The dashboard can read the data but cannot change it. Because it is all in Docker, every member can start the same system.

### Slide 6: System flowchart (Speaker 2)
Here is one run, step by step. A timer starts the collection. We download from the source and check that it is complete. If not, we stop, show the error, and the old data stays. If it is complete, we save the raw records in bronze and clean them into silver. The AI estimates records that have no score. Then gold joins the three sources on the CVE ID, and the dashboard shows the answers.

### Slide 7: Automation with n8n (Speaker 2)
This is our real NVD workflow in n8n, and it runs every six hours. It asks NVD only for records that changed since the last successful run, saves them, waits ten seconds, and asks for the next page. Then it refreshes the clean tables and asks the AI model for estimates. We tested three things. Running it twice makes no duplicates. If a download fails, the old data stays and the error is shown in red. And we stay inside the NVD usage limits.

### Slide 8: Bronze, silver, gold (Speaker 2)
Bronze keeps the raw records exactly as they arrived: about 235 thousand from NVD. Silver is the clean version. We remove rejected records and tidy the text, and about 230 thousand remain, one row for each vulnerability. Gold has eight views with the answers for the dashboard. Why three layers? If we find a mistake in our cleaning, we can fix the rule and rebuild, because the raw data is still there. Next, we will show what we found.

### Slide 9: What Cambodia was warned about (Speaker 3)
Here are the 36 vulnerabilities by published severity. 11 are Critical, 22 are High, 3 are Medium, and none are Low. The orange part shows the ones that attackers are known to use: 6 in total. They are in products from Cisco, Fortinet, PHP, Microsoft Office and VMware. These are the ones we would fix first. Please note: the KEV list covers the whole world. It does not prove that an attack happened in Cambodia.

### Slide 10: Severity is not the same as use (Speaker 3)
This is our most useful example. This Microsoft Office vulnerability is only Medium, with a score of 6.5. If we sort by severity, it goes to the bottom of the list. But it is on the KEV list, so attackers have already used it. Severity says how bad something could be. KEV says it has really been used. They are different, and we need both. That is why we joined the sources.

### Slide 11: The worldwide trend (Speaker 3)
This chart is worldwide, not only Cambodia. In January 2024, NVD published about two and a half thousand vulnerabilities. In November 2026 it published more than seventeen thousand. This means more were published. It does not mean more attacks. The dark part shows records that nobody has scored. There are 6,678 of them now. Most records without a score are recent, from August 2026 onwards. Our AI gives a first estimate while they wait.

### Slide 12: Our AI model (Speaker 4)
We did not build a model from zero. We took an existing language model, DistilBERT, and trained it on NVD descriptions that already have a score. This is called fine-tuning. We compared it with two simple methods. Always saying Medium is right 46 percent of the time. Counting words gets 57 percent. Our model gets 60 percent. The second score, macro-F1, treats all four levels as equally important, and our model is best there too. The improvement over word counting is small, about 3 points of accuracy. We always label it AI estimate, never an official score.

### Slide 13: Where the model is strong and weak (Speaker 4)
We want to be honest about the model. It recognises 72 percent of Critical records and 67 percent of Medium. But it finds only 20 percent of Low, so it is weak there. For security, missing a Critical one is worse than missing a Low one. We also show the confidence. When the model is 80 percent sure or more, it is right 80 percent of the time. Under 50 percent we write the word uncertain. And 94 percent of the answers are correct or only one level away. Now my teammate will show you the real system.

### Slide 14: Live demo (Speaker 5)
This is our dashboard, running on this laptop. First, at the top you see the main numbers. I turn on Only those used by attackers, and six are left, with the Khmer title of each alert. Next, the severity trend, and the vendors with the most new vulnerabilities in the last 30 days. A long bar does not mean a bad product: some vendors report every small fix. Last, I paste a description: A remote attacker without an account can run any command on the server. The model answers Critical, with 83 percent confidence.

### Slide 15: Limits and next steps (Speaker 5)
Every project has limits, and we want to say ours clearly. We have only seven alerts, because the CamCERT feed keeps recent posts. We prepared a loader, so older alerts from 2026 can be added. The KEV list is worldwide, so we never claim an attack in Cambodia. The AI is wrong about four times in ten, so a person must check important cases. And the timers work only while the laptop is on, but the next run collects the NVD changes we missed.

### Slide 16: Conclusion (Speaker 5)
To answer our question: Cambodia was warned about 36 vulnerabilities in these seven alerts. Most are severe: 11 Critical and 22 High. And 6 are already used by attackers, including one that is only Medium. So our advice is simple. Fix those 6 first, then the other Critical ones. Thank you for listening. We are happy to answer your questions.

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
