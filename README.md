# CyberWatch Cambodia

**Cambodia Cybersecurity Advisory Monitoring and Analytics Using Automated ETL and AI**
University Data Mining final project.

> Which software vulnerabilities is Cambodia being warned about, how severe are they, and are attackers already using them?

![The dashboard: 7 alerts, 36 vulnerabilities, 33 rated Critical or High, 6 known to be used by attackers](docs/dashboard.png)

**What we found (24 December 2026):** 33 of the 36 vulnerabilities are Critical or High, so severity alone does not show what to fix first. Only **6** are known to be used by attackers, and one of those is only Medium. Fix those 6 first.

## How it works
```mermaid
flowchart LR
    S["NVD, CamCERT, CISA KEV"] --> N["n8n<br>collects on a timer"]
    N --> B["Bronze<br>raw data"]
    subgraph PostgreSQL
        B --> V["Silver<br>clean data"] --> G["Gold<br>answers"]
    end
    A["DistilBERT<br>AI estimate"] <--> V
    G --> D["Streamlit<br>dashboard"]
```

| Source | What it gives us | When |
|---|---|---|
| [NVD](https://nvd.nist.gov) | Vulnerability details and scores | Every 6 hours |
| [CamCERT](https://www.camcert.gov.kh) | What Cambodia was warned about | Daily at 10:00 |
| [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | Vulnerabilities attackers have really used, anywhere in the world | Daily at 10:15 |

All three are joined on the **CVE ID**, the unique ID of each vulnerability.

## What is in each folder
| Folder or file | What it holds |
|---|---|
| `docker-compose.yml` | Starts the four parts: database, n8n, AI model, dashboard |
| `database/` | Tables, cleaning rules and gold views (SQL) |
| `n8n/` | The three workflows |
| `loaders/` | Small programs that load history files |
| `model/` | Runs our AI model. `train_severity.ipynb` is how we trained it |
| `dashboard/` | The dashboard, all in `app.py` |
| `results/` | Test results and AI estimates |
| `docs/` | Database diagram and pictures |
| `presentation/` | Speaking parts, system report, backup slides and demo video |

## What you need
- Windows with [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running, and [Git](https://git-scm.com/downloads)
- About 8 GB free on drive C, 8 GB of memory, and internet
- `severity_export.zip`, our trained model (249 MB). It is too big for the code, so download it from the **Releases** section of this repository

## Set up (once)
Open PowerShell in the folder where you keep your projects, and do these steps in order.

**1. Get the project.** You need to be invited to this private repository first.
```powershell
git clone https://github.com/ROXYTINA/CyberWatch_Cambodia..git CyberWatch_Cambodia
cd CyberWatch_Cambodia
```
Unzip `severity_export.zip` in this folder, so that `severity_model/model.safetensors` exists. If Windows asks, replace the files in `results`: they are the same.

**2. Make your password file.** Copy the example, then change the password in `.env` (letters and numbers only).
```powershell
Copy-Item .env.example .env
notepad .env
```
Never share or upload `.env`. Choose the password now: the database keeps the first one it is given.

**3. Start everything.** The first time downloads about 1-2 GB.
```powershell
docker compose up -d --build
```

**4. Load the NVD history, 2023 to 2026.** The first command downloads 66 MB; the second loads one year at a time.
```powershell
mkdir data/nvd_history -Force; foreach ($y in 2023..2026) { curl.exe -fL -o data/nvd_history/CVE-$y.json.xz https://github.com/fkie-cad/nvd-json-data-feeds/releases/latest/download/CVE-$y.json.xz }
foreach ($y in 2023..2026) { docker compose exec model python /loaders/load_nvd_history.py $y }
```
The files are a public daily copy of NVD made by Fraunhofer FKIE. Loading one twice is safe: an older record never replaces a newer one.

**5. Put our database login and the three workflows into n8n, and turn on the timers.**
```powershell
docker compose exec n8n sh -c 'sed s/FROM_ENV/$POSTGRES_PASSWORD/ /import/credentials.json > /tmp/login.json; n8n import:credentials --input=/tmp/login.json; rm /tmp/login.json'
docker compose exec n8n n8n import:workflow --separate --input=/import/workflows
docker compose exec n8n n8n publish:workflow --id=nvdcollect000001
docker compose exec n8n n8n publish:workflow --id=camcertdaily0001
docker compose exec n8n n8n publish:workflow --id=kevdaily00000001
docker compose restart n8n
```

**6. Run each workflow once.** Open http://localhost:5678 and create the owner account (it stays on this computer). If n8n offers a free license key, click **Skip**. If it offers the n8n Assistant, click **Set up later in Settings**.
Open each workflow and click **Execute workflow**. NVD takes about 5 minutes, because it also asks the AI model for estimates. The others take seconds.

**7. Open the dashboard:** http://localhost:8501

Your numbers can differ from our slides. The slides show 24 December 2026, and your copy collects newer data.

## Every day
| To do | How |
|---|---|
| Start | Open Docker Desktop, then `docker compose up -d` |
| Stop, keeping the data | `docker compose stop` |
| Check that all four parts run | `docker compose ps` |

**Never run `docker compose down -v`:** it deletes the database.

The timers work **only while Docker is on**. A run missed because the computer was off is not repeated. The next one catches up, or click **Execute workflow**.
n8n lists only failed runs under **Executions**. We do not save successful ones, to save disk space. The history of NVD runs is in the table `bronze.runs`.

## Working together
Get the newest version before you start, work on your own branch, then open a pull request on GitHub.
```powershell
git switch main
git pull
git switch -c my-change
```
```powershell
git add .
git commit -m "Say what you changed"
git push -u origin my-change
```
Git skips `.env`, the AI model and the downloaded data by itself. If you change a workflow inside n8n, download it as JSON and replace the file in `n8n/workflows`, or the change stays only on your computer.

## If something goes wrong
| What you see | What to do |
|---|---|
| `Copy .env.example to .env first` | You skipped step 2 |
| `password authentication failed` | The password in `.env` was changed after the first start. Put the old one back |
| `port is already allocated` | Another program uses that port. Close it and start again |
| The dashboard says the database is not answering | `docker compose up -d`, then reload the page |
| The dashboard says the AI model is not answering | Wait a minute after starting, then try again. If it continues, check that `severity_model/model.safetensors` exists |
| http://localhost:5678 does not open | n8n is stopped. Run `docker compose up -d` and wait 30 seconds |
| A workflow run is red in n8n | Open **Executions** to read the reason. The old data is still there. Run it again later |

## The AI model
We fine-tuned DistilBERT, an existing language model, on NVD descriptions that already had a score. It reads a description and answers Low, Medium, High or Critical.

| Method | Accuracy | Macro-F1 |
|---|---|---|
| Always answer Medium | 45.9% | 0.157 |
| Counting words | 56.8% | 0.461 |
| **Our DistilBERT** | **60.2%** | **0.501** |

It is weak on Low: it finds only 20% of them. Its answer is always an **AI estimate**, never an official score.
```powershell
Invoke-RestMethod http://localhost:8000/predict -Method Post -ContentType application/json -Body '{"text":"A remote attacker without an account can run any command on the server."}'
```
The answer is a probability for each severity.

## The database
![Database diagram of the silver layer](docs/ERD.png)

- **Bronze** `bronze.cve_raw`: records exactly as NVD sent them. `bronze.runs`: history of NVD collections.
  `bronze.kev_raw` and `bronze.camcert_raw`: the other two sources.
- **Silver** (cleaned, joined on the CVE ID):
  `vulnerabilities` and `vulnerability_products` (NVD), `camcert_alerts` and `camcert_alert_cves` (CamCERT),
  `known_exploited` (CISA KEV), `ai_estimates` (our model's estimates, never official scores).
- **Gold** (answers for the dashboard): `cambodia_alerts`, `days_to_alert`, `severity_by_month`, `top_vendors`,
  `unscored_vulnerabilities`, `daily_counts`, `new_vulnerabilities`, `vulnerability_details`.

Look inside:
```powershell
docker compose exec postgres psql -U nvd -c "SELECT * FROM gold.top_vendors LIMIT 10"
```
Other programs, such as pgAdmin, connect to `localhost:15432`; database and user are both `nvd`; the password is in your `.env` file.

## The workflows
**CamCERT and KEV:** every day -> download -> **Complete?** -> yes: save to the database / no: stop and show the error.

**NVD:**
| Box in n8n | What it does |
|---|---|
| Every 6 hours / Run now | Starts the collection |
| Start run | Works out which dates to ask for (from the latest finished run or history load) and notes that a run began |
| Get page from NVD | Downloads up to 2,000 records. Tries again if the connection breaks |
| Save to bronze | Stores the records unchanged |
| More pages? / Wait 10 seconds | Repeats until all pages are saved. The pause keeps us inside NVD's limits |
| Refresh silver and gold | Cleans the data, updates the dashboard tables and marks the run finished |
| Estimate severity | Asks our model to estimate every new or changed record that nobody has scored |

If a run fails, the next one starts from the last *finished* run, so no records are lost.

## Load older CamCERT alerts from a file
Save the file as `data/camcert_2026.csv` with the columns `title, date, link, cve_ids`.
Dates look like `2026-11-26`. Put several CVE IDs in one cell, separated by spaces. In Excel, save as **CSV UTF-8**.
```powershell
docker compose exec model python /loaders/load_camcert_csv.py
```
You can correct the file and run it again. Alerts already collected from the feed are not duplicated or overwritten.

## Limits
- The KEV list is worldwide. It does **not** show that Cambodia was attacked.
- The CamCERT feed holds only recent posts, so we have 7 alerts.
- The system reads public information. It does not scan computers or detect attacks.

## Credits
CamCERT alerts are credited to CamCERT (camcert.gov.kh). We store only their title, date, link and CVE IDs.

This product uses data from the NVD API but is not endorsed or certified by the NVD.
