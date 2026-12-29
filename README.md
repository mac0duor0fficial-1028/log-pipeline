Log Pipeline

An automated, idempotent server access log ingestion pipeline built with Bash, Python (pandas, psycopg2), PostgreSQL, Docker, and GitHub Actions CI.

Overview

This project simulates realistic HTTP server traffic, transforms and deduplicates raw log entries, and bulk-loads them into a PostgreSQL database for querying and monitoring.



Key Features

• Simulated Log Generation: Generates timestamped HTTP access logs (timestamp, method, endpoint, status_code, response_time_ms) via Bash and cron scheduling.
• Pandas Transformation: Parses whitespace-delimited logs, validates data types, strips units (ms), and filters out malformed or duplicate lines.
• Idempotent PostgreSQL Loading: Uses psycopg2 (execute_values) paired with a composite unique constraint (ON CONFLICT DO NOTHING) to prevent duplicate database records across repeated runs.
• Containerized Stack: Orchestrates PostgreSQL and the Python ETL runner via Docker Compose with automatic schema initialization (sql/init.sql).
• Automated CI Pipeline: Lints Python code (ruff), validates shell scripts (shellcheck), runs an end-to-end integration test against PostgreSQL, and verifies Docker image builds on every push.

Project Structure

Show Code
Download diagram SVG

Getting Started


1. Clone and Configure Environment

```bash
git clone <your-repo-url>
cd log-pipeline
cp .env.example .env
```

Use code with caution.
Update .env with your preferred PostgreSQL credentials if needed.

2. Generate Sample Server Logs

Make the log generator executable and append sample events to logs/access.log:
```bash
chmod +x scripts/generate_logs.sh
./scripts/generate_logs.sh 25
```
Use code with caution.

3. Run the Pipeline with Docker Compose

Build the ETL container, initialize PostgreSQL (logs.access_logs), and ingest the logs:
```bash
docker compose up --build
```
Use code with caution.

To ingest newly generated logs on subsequent runs:
```bash
docker compose run --rm etl
```
Use code with caution.

Sample Queries

Connect to the containerized PostgreSQL instance and inspect your ingested data:
```bash
docker exec -it log-pipeline-db psql -U postgres -d logs_db
```

Use code with caution.

View recent log entries:
```sql
SELECT * FROM logs.access_logs
ORDER BY event_timestamp DESC
LIMIT 10;
```

Use code with caution.
Check error counts and average latency by endpoint:

```sql
SELECT
    endpoint,
    http_method,
    COUNT(*) AS total_requests,
    COUNT(*) FILTER (WHERE status_code >= 500) AS server_errors,
    ROUND(AVG(response_time_ms), 2) AS avg_response_ms
FROM logs.access_logs
GROUP BY endpoint, http_method
ORDER BY total_requests DESC;
```

Use code with caution.

License

This project is licensed under the terms of the LICENSE file.
