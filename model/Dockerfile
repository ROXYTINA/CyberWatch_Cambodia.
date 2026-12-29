FROM python:3.12-slim
# The small CPU-only version of PyTorch: no graphics card needed
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir "transformers==5.24.1" fastapi uvicorn "psycopg[binary]"
WORKDIR /app
CMD ["uvicorn", "service:app", "--host", "0.0.0.0", "--port", "8000"]
