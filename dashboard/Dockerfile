FROM python:3.12-slim
RUN pip install --no-cache-dir "streamlit==1.69.0" "psycopg[binary]"
WORKDIR /app
CMD ["streamlit", "run", "app.py"]
