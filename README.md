# FastAPI + Prometheus + Grafana (POC)

This is a small POC showing how to **instrument an API** with Prometheus metrics, **scrape** them with Prometheus, and **visualize** them in Grafana.

## What this app exposes

The service (FastAPI) has two endpoints:

- `GET /run-task` (alias: `GET /run-metrics`)
  - Increments a **Counter** for total calls.
  - Measures execution time via a **Histogram**.
  - Updates **Gauge** values for CPU% and Memory% using `psutil`.
  - Sleeps for a random duration to mimic an “agentic/AI task”.

- `GET /metrics`
  - Exposes Prometheus metrics in plaintext format via `prometheus_client.generate_latest()`.

### Metric types used

- **Counter**: monotonically increases (great for “number of requests”).
- **Histogram**: measures distribution of durations (also provides `_count`, `_sum` and bucket series).
- **Gauge**: a value that can go **up and down** (e.g., CPU utilization, memory usage, queue depth, temperature).

## Setup (Python venv)

From the project folder:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run the FastAPI app

Run using Uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Quick checks:

```bash
curl http://localhost:8000/run-task
curl http://localhost:8000/run-metrics
curl http://localhost:8000/metrics | head
```

## Run Prometheus

This repo includes [prometheus.yml](prometheus.yml) configured to scrape every 5 seconds:

- Target: `localhost:8000`
- Scrape endpoint: `/metrics` (Prometheus default)

Run Prometheus:

```bash
prometheus --config.file=prometheus.yml
```

Then open Prometheus UI:

- http://localhost:9090

You can search for these metrics:

- `agent_requests_total`
- `agent_task_duration_seconds_bucket`
- `agent_cpu_simulation`
- `agent_mem_simulation`

## Run Grafana (macOS via Homebrew)

Start Grafana:

```bash
brew services start grafana
```

Open Grafana:

- http://localhost:3000

### Add Prometheus as a datasource

1. Go to **Connections** → **Data sources**
2. Add **Prometheus**
3. Set URL to: `http://localhost:9090`
4. Save & test

### Create a dashboard

Create a new dashboard and add panels using PromQL queries like:

- Requests total (counter)
  - `agent_requests_total`

- Requests rate (per second)
  - `rate(agent_requests_total[1m])`

- p95 latency (histogram)
  - `histogram_quantile(0.95, sum by (le) (rate(agent_task_duration_seconds_bucket[5m])))`

- Average latency
  - `rate(agent_task_duration_seconds_sum[5m]) / rate(agent_task_duration_seconds_count[5m])`

- CPU and Memory gauges
  - `agent_cpu_simulation`
  - `agent_mem_simulation`

## Notes

- Prometheus will keep scraping `/metrics` on its interval; the CPU/memory gauges update when you hit `/run-task` (or `/run-metrics`).
- If you don’t see changes, generate traffic by calling `/run-task` a few times.
