import sys
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from config import Config

COLUMNS = [
    "event_timestamp",
    "http_method",
    "endpoint",
    "status_code",
    "response_time_ms",
]

def extract_and_transform(log_path) -> pd.DataFrame:
    """Read access.log with pandas, clean columns, and drop invalid/duplicate rows."""
    if not log_path.exists():
        print(f"Log file not found at {log_path}. Nothing to ingest.")
        return pd.DataFrame(columns=COLUMNS)

    df = pd.read_csv(
        log_path,
        sep=r"\s+",
        names=COLUMNS,
        header=None,
        on_bad_lines="skip",
        dtype=str,
    )

    if df.empty:
        return df

    initial_count = len(df)

    # Parse and validate types
    df["event_timestamp"] = pd.to_datetime(
        df["event_timestamp"], format="%Y-%m-%dT%H:%M:%SZ", utc=True, errors="coerce"
    )
    df["http_method"] = df["http_method"].str.strip().str.upper()
    df["endpoint"] = df["endpoint"].str.strip()
    df["status_code"] = pd.to_numeric(df["status_code"], errors="coerce")
    df["response_time_ms"] = pd.to_numeric(
        df["response_time_ms"].str.removesuffix("ms"), errors="coerce"
    )

    # Drop malformed rows and deduplicate within the current file batch
    df = df.dropna(subset=COLUMNS).drop_duplicates(subset=COLUMNS).copy()

    df["status_code"] = df["status_code"].astype(int)
    df["response_time_ms"] = df["response_time_ms"].astype(int)

    dropped = initial_count - len(df)
    if dropped > 0:
        print(f"Filtered out {dropped} malformed or in-batch duplicate row(s).")

    return df

def load_to_postgres(df: pd.DataFrame) -> None:
    """Bulk-insert cleaned DataFrame records into logs.access_logs, ignoring existing rows."""
    if df.empty:
        print("No valid records to load.")
        return

    records = list(df[COLUMNS].itertuples(index=False, name=None))

    insert_sql = """
        INSERT INTO logs.access_logs (
            event_timestamp,
            http_method,
            endpoint,
            status_code,
            response_time_ms
        )
        VALUES %s
        ON CONFLICT ON CONSTRAINT uq_access_log_event DO NOTHING
    """

    conn = None
    try:
        conn = psycopg2.connect(**Config.db_params())
        with conn:
            with conn.cursor() as cur:
                execute_values(cur, insert_sql, records, page_size=500)
                inserted = cur.rowcount
        skipped_existing = len(records) - max(inserted, 0)
        print(
            f"ETL complete: {inserted} new row(s) inserted, "
            f"{skipped_existing} existing duplicate(s) skipped."
        )
    except psycopg2.Error as err:
        print(f"PostgreSQL error: {err}", file=sys.stderr)
        sys.exit(1)
    finally:
        if conn:
            conn.close()

def run_etl() -> None:
    df = extract_and_transform(Config.LOG_FILE_PATH)
    load_to_postgres(df)

if __name__ == "__main__":
    run_etl()

