import time
import random
from fastapi import FastAPI
from fastapi.responses import Response
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
import psutil

app = FastAPI()

REQUEST_COUNT = Counter("agent_requests_total", "Total agent requests")
TASK_TIME = Histogram("agent_task_duration_seconds", "Task duration")
CPU_SIM = Gauge("agent_cpu_simulation", "Simulated CPU load")
MEM_SIM = Gauge("agent_mem_simulation", "Simulated Memory load")

@app.get("/run-task")
@app.get("/run-metrics")
def run_task():
    REQUEST_COUNT.inc()

    with TASK_TIME.time():
        work_time = random.uniform(0.5, 3)
        cpu = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory().percent
        CPU_SIM.set(cpu)
        MEM_SIM.set(mem)
        time.sleep(work_time)

    return {"status": "task completed", "duration": work_time}

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)