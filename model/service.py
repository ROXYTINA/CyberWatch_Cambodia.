"""Runs our trained DistilBERT model. n8n calls /estimate; the dashboard demo box calls /predict."""
import psycopg
import torch
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoModelForSequenceClassification, AutoTokenizer

LABELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
MAX_TOKENS = 192   # same as in training

tokenizer = AutoTokenizer.from_pretrained("/severity_model")
model = AutoModelForSequenceClassification.from_pretrained("/severity_model").eval()
app = FastAPI(title="Severity estimates (not official scores)")


def predict(texts, batch=32):
    """Return four probabilities for each text, in the order of LABELS."""
    result = []
    for i in range(0, len(texts), batch):
        enc = tokenizer(texts[i:i + batch], truncation=True, max_length=MAX_TOKENS, padding=True, return_tensors="pt")
        with torch.no_grad():
            logits = model(input_ids=enc["input_ids"], attention_mask=enc["attention_mask"]).logits
        result += torch.softmax(logits, -1).tolist()
    return result


class Text(BaseModel):
    text: str


@app.post("/predict")
def predict_one(body: Text):
    """Demo box: estimate the severity of one description."""
    return dict(zip(LABELS, predict([body.text])[0]))


@app.post("/estimate")
def estimate_new():
    """Pipeline: estimate every record that nobody has scored and that is new or changed."""
    # The address and password come from docker-compose.yml and .env
    with psycopg.connect() as db:
        rows = db.execute("""
            SELECT c.cve_id, c.description
            FROM silver.vulnerabilities c
            JOIN bronze.cve_raw r USING (cve_id)
            LEFT JOIN silver.ai_estimates e USING (cve_id)
            WHERE NOT c.has_score AND (e.cve_id IS NULL OR e.estimated_at < r.fetched_at)""").fetchall()
        for (cve_id, _), p in zip(rows, predict([text for _, text in rows])):
            db.execute("""
                INSERT INTO silver.ai_estimates (cve_id, estimated_severity, confidence)
                VALUES (%s, %s, %s)
                ON CONFLICT (cve_id) DO UPDATE SET estimated_severity = excluded.estimated_severity,
                    confidence = excluded.confidence, estimated_at = now()""",
                       (cve_id, LABELS[p.index(max(p))], max(p)))
    return {"estimated": len(rows)}
