import os
import requests
import psycopg2
from psycopg2 import sql


def get_db_connection():
    """Create a PostgreSQL connection using environment variables."""
    host = os.getenv("DB_HOST", "postgres")
    db = os.getenv("DB_NAME", "airflow")
    user = os.getenv("DB_USER", "airflow")
    password = os.getenv("DB_PASSWORD", "airflow")

    return psycopg2.connect(
        host=host,
        dbname=db,
        user=user,
        password=password
    )


def create_table_if_not_exists(conn):
    """Ensure the stock_data table exists."""
    query = """
    CREATE TABLE IF NOT EXISTS stock_data (
        id SERIAL PRIMARY KEY,
        symbol TEXT NOT NULL,
        open NUMERIC,
        high NUMERIC,
        low NUMERIC,
        close NUMERIC,
        volume BIGINT,
        api_timestamp TIMESTAMP,
        ingested_at TIMESTAMP DEFAULT NOW()
    );
    """
    with conn.cursor() as cur:
        cur.execute(query)
        conn.commit()


def fetch_stock_data():
    """Fetch stock data from Alpha Vantage and store it in PostgreSQL."""
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
    symbol = os.getenv("STOCK_SYMBOL", "AAPL")

    if not api_key:
        print("ERROR: ALPHA_VANTAGE_API_KEY is not set")
        return

    url = (
        "https://www.alphavantage.co/query"
        f"?function=TIME_SERIES_INTRADAY&symbol={symbol}"
        "&interval=60min&outputsize=compact"
        f"&apikey={api_key}"
    )

    try:
        # --- Fetch data ---
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()

        if "Time Series (60min)" not in data:
            print(" ERROR: Unexpected API response:", data)
            return

        time_series = data["Time Series (60min)"]
        latest_timestamp = sorted(time_series.keys())[-1]
        latest = time_series[latest_timestamp]

        open_price = latest.get("1. open")
        high_price = latest.get("2. high")
        low_price = latest.get("3. low")
        close_price = latest.get("4. close")
        volume = latest.get("5. volume")

        if close_price is None:
            print("ERROR: Missing closing price")
            return

        # --- Insert into database ---
        conn = get_db_connection()
        create_table_if_not_exists(conn)

        insert_query = sql.SQL("""
            INSERT INTO stock_data 
            (symbol, open, high, low, close, volume, api_timestamp)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """)

        with conn.cursor() as cur:
            cur.execute(
                insert_query,
                (
                    symbol,
                    open_price,
                    high_price,
                    low_price,
                    close_price,
                    int(volume) if volume else None,
                    latest_timestamp,
                )
            )
            conn.commit()

        conn.close()
        print(f" Successfully inserted data for {symbol} at {latest_timestamp}")

    except requests.exceptions.RequestException as e:
        print("HTTP Error:", str(e))

    except psycopg2.Error as e:
        print(" Database Error:", str(e))

    except Exception as e:
        print(" Unexpected Error:", str(e))
