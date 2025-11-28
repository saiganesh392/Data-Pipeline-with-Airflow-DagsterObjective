# Dockerized Stock Market Data Pipeline (Airflow)

## Overview

This project is a Dockerized data pipeline that:

- Fetches stock market data from the free Alpha Vantage API
- Parses the JSON response
- Stores the data in a PostgreSQL table
- Uses Apache Airflow to orchestrate the pipeline on a schedule
- Uses environment variables to keep API keys and credentials secure

## Requirements

- Docker
- Docker Compose
- Alpha Vantage API key (free)

## Project Structure

- `docker-compose.yml` – starts PostgreSQL and Airflow
- `airflow/Dockerfile` – custom Airflow image with extra Python packages
- `airflow/dags/stock_dag.py` – Airflow DAG defining the pipeline
- `airflow/scripts/fetch_stock.py` – Python script to fetch and store data
- `.env` – environment variables (API key, stock symbol)
- `README.md` – documentation

## Setup

1. Clone the repository and go into the folder.

2. Create a `.env` file in the root:
   ```bash
   ALPHA_VANTAGE_API_KEY=your_api_key_here
   STOCK_SYMBOL=AAPL
