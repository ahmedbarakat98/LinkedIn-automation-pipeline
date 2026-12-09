FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Africa/Cairo

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    cron \
    tzdata \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN echo "0 10 * * * cd /app && /usr/local/bin/python /app/run_daily.py >> /app/pipeline.log 2>&1" > /etc/cron.d/linkedin-pipeline \
    && chmod 0644 /etc/cron.d/linkedin-pipeline \
    && crontab /etc/cron.d/linkedin-pipeline

CMD ["cron", "-f"]