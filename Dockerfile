FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 NPIP_DB=/runtime/npip.sqlite3
WORKDIR /app
COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-fas poppler-utils && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt && mkdir /runtime && chown 65534:65534 /runtime
COPY app ./app
COPY frontend ./frontend
COPY data/synthetic ./data/synthetic
COPY data/simulation ./data/simulation
USER 65534:65534
EXPOSE 8000
HEALTHCHECK --interval=20s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=2)"
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]
