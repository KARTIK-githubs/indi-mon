FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 TF_CPP_MIN_LOG_LEVEL=2 TF_NUM_INTRAOP_THREADS=1 TF_NUM_INTEROP_THREADS=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY web.py inference.py monuments.py index.html demo.css demo.js sample-*.jpg sample-*.png indimon_monument_model.h5 ./
RUN useradd --create-home indimon
USER indimon
EXPOSE 7860
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-7860} --workers 1 --threads 2 --timeout 90 web:app"]
