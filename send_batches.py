import json
import httpx
import asyncio
import time
import os
import csv
from datetime import datetime

# Config
JSON_FILE = "dummy_patients_data.json"
SERVER_URL = "http://localhost:8001/api/patients"
BATCH_SIZE = 1000
MAX_RETRIES = 3
DELAY_BETWEEN_BATCHES = 0.2

LOG_CSV = "100kbatch_logs.csv"
LOG_JSON = "100kbatch_logs.json"
batch_logs = []

def load_data():
    if not os.path.exists(JSON_FILE):
        raise FileNotFoundError(f"{JSON_FILE} not found.")
    with open(JSON_FILE, 'r') as f:
        data = json.load(f)
    print(f"📄 Loaded {len(data)} records from JSON.")
    return data

def chunk_data(data, size):
    return [data[i:i + size] for i in range(0, len(data), size)]

async def send_batch(client, batch, batch_num):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            start = time.time()
            response = await client.post(SERVER_URL, json=batch)
            elapsed = time.time() - start

            log_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "batch_number": batch_num,
                "records_sent": len(batch),
                "round_trip_time_sec": round(elapsed, 4),
                "server_time_sec": None,
                "status": "success"
            }

            if response.status_code == 200:
                server_time = response.json().get("server_processing_time")
                log_entry["server_time_sec"] = server_time
                print(f"✅ Batch {batch_num} | RTT: {elapsed:.2f}s | Server: {server_time}s")
                batch_logs.append(log_entry)
                return
            else:
                log_entry["status"] = f"HTTP {response.status_code}"
                print(f"❌ Batch {batch_num} failed (HTTP {response.status_code}) - Attempt {attempt}")
        except Exception as e:
            log_entry["status"] = f"Exception: {str(e)}"
            print(f"❌ Batch {batch_num} exception: {e} - Attempt {attempt}")

        await asyncio.sleep(1)

    # Failed after retries
    batch_logs.append({
        "timestamp": datetime.utcnow().isoformat(),
        "batch_number": batch_num,
        "records_sent": len(batch),
        "round_trip_time_sec": None,
        "server_time_sec": None,
        "status": "failed"
    })

async def main():
    data = load_data()
    batches = chunk_data(data, BATCH_SIZE)
    print(f"🚀 Sending {len(data)} records in {len(batches)} batches...")

    async with httpx.AsyncClient(timeout=60) as client:
        for i, batch in enumerate(batches, 1):
            await send_batch(client, batch, i)
            await asyncio.sleep(DELAY_BETWEEN_BATCHES)

    print("✅ All batches processed. Saving logs...")
    save_logs()
    print(f"📝 Logs saved to {LOG_CSV} and {LOG_JSON}")

def save_logs():
    # Save CSV
    with open(LOG_CSV, mode="w", newline="", encoding="utf-8") as csvfile:
        fieldnames = batch_logs[0].keys()
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(batch_logs)

    # Save JSON
    with open(LOG_JSON, mode="w", encoding="utf-8") as jsonfile:
        json.dump(batch_logs, jsonfile, indent=2)

if __name__ == "__main__":
    asyncio.run(main())
