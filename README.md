# Job Market Analyzer

Real-time job market analytics dashboard built with Streamlit, MySQL, and Kafka.

## Features

- Real-time dashboard pages for overview, salaries, skills, reviews, and live analytics
- Fake job detection based on salary anomalies
- Kafka-based mock job posting stream
- MySQL-backed analytics storage

## Setup

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Create your local env file:

```powershell
Copy-Item .env.example .env
```

3. Update `.env` with your MySQL and Kafka settings.

## Run

Initialize the database:

```powershell
python create_database_schema.py
```

Start the producer:

```powershell
python kafka_producer.py
```

Process streaming jobs:

```powershell
python simplified_processor.py
```

Run the dashboard:

```powershell
streamlit run app.py
```

## GitHub Push

This repo is prepared so secrets stay out of GitHub:

- Credentials are no longer hardcoded in `config.py`
- `.env` is ignored
- `.env.example` shows the required variables
- Python cache files are ignored

If this folder is not already its own git repo, run:

```powershell
git init
git branch -M main
git remote add origin https://github.com/DHEERAJREDDY-12/JobMarketAnalyzer.git
git add .
git commit -m "Initial commit"
git push -u origin main
```
