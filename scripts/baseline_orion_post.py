import json
import time
import urllib.request
from datetime import datetime, timezone

URL = "http://localhost:1026/v2/entities?options=upsert"
HEADERS = {
    "Content-Type": "application/json",
    "fiware-service": "hospital",
    "fiware-servicepath": "/urgencias",
}

N = 20
latencies = []

for _ in range(N):
    em = datetime.now(timezone.utc).isoformat()
    payload = {
        "id": "B",
        "type": "Paciente",
        "TimeInstant": {"type": "DateTime", "value": em},
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers=HEADERS,
        method="POST",
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=1) as resp:
        resp.read()
    latencies.append((time.perf_counter() - t0) * 1000.0)
    time.sleep(1.0)

latencies.sort()
med = latencies[int(len(latencies) * 0.50)]
p95 = latencies[int(len(latencies) * 0.95)]
print(f"n={len(latencies)} med={med:.1f} ms p95={p95:.1f} ms")
