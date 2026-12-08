# Autonomous E-Commerce Data Pipeline & AI Dashboard

This Apache Airflow project automatically processes raw e-commerce sales data, performs RFM customer segmentation, generates AI-powered business insights, and sends anomaly alerts via Telegram.

The system is designed around a microservices architecture and can be launched using **Docker Compose**.

## Features

* **Data Ingestion:** Since I could not find a suitable live streaming data source, I used a static e-commerce sales dataset. Starting from the first order date in the dataset, I simulated a live data flow by manually triggering the pipeline.
* **ETL Processes:** Apache Airflow orchestrates the calculation of daily KPIs and cumulative RFM (Recency, Frequency, Monetary) segments, which are stored in PostgreSQL using UPSERT operations.
* **LLM Integration (Gemini AI):** Daily data is sent to the Google Gemini API to automatically generate insights into business opportunities, critical risks, and immediate action plans.
* **Data Observability:** A Telegram bot sends instant mobile notifications when sales suddenly increase or decrease by more than 50%.
* **Decoupled Presentation Layer:** Data is exposed through FastAPI and visualized on an asynchronous, Tabler-based dashboard.

## Architecture & Tech Stack

* **Orchestration:** Apache Airflow
* **Database:** PostgreSQL (with JSONB support)
* **Backend API:** FastAPI & Uvicorn
* **Artificial Intelligence:** Google Generative AI (Gemini 3.5 Flash)
* **Frontend:** HTML5, Bootstrap 5, Vanilla JS, Chart.js, Tabler UI
* **Containerization:** Docker & Docker Compose
* **Notifications:** Telegram API

![DataOps Executive Dashboard](assets/dashboard.png)
![Airflow DAG and Tasks](assets/airflow.png)

## Project Structure

```text
├── dags/
│   └── ecommerce_pipeline.py    # Airflow DAG definition
├── scripts/
│   ├── process_data.py          # Data cleaning and RFM calculations (Pandas)
│   ├── ai_action.py             # Gemini LLM requests
│   ├── alert_bot.py             # Telegram anomaly detection script
│   └── init_db.py               # Database table initialization
├── api/
│   ├── main.py                  # FastAPI application
│   ├── requirements.txt         # API dependencies
│   └── Dockerfile               # Backend container image
├── frontend/
│   ├── index.html               # Tabler dashboard
│   ├── index2.html              # Experimental Tabler dashboard
│   └── Dockerfile               # Nginx container image
└── docker-compose.yml           # System-wide orchestration
```
