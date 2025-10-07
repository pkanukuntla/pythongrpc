from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
import httpx
import time

app = FastAPI()

SERVER_URL = "http://localhost:8001/api/patients"
BATCH_SIZE = 1000

@app.post("/send-patients/")
async def send_patients(data: List[Dict]):
    total_records = len(data)
    print(f"Received {total_records} records to send")

    def chunk(data, size):
        return [data[i:i + size] for i in range(0, len(data), size)]

    batches = chunk(data, BATCH_SIZE)
    durations = []

    async with httpx.AsyncClient() as client:
        for i, batch in enumerate(batches, start=1):
            start = time.time()
            response = await client.post(SERVER_URL, json=batch)
            elapsed = time.time() - start

            if response.status_code != 200:
                print(f"❌ Batch {i} failed: {response.text}")
            else:
                print(f"✅ Batch {i}: {len(batch)} records in {elapsed:.2f}s")
            durations.append(elapsed)

    avg = sum(durations) / len(durations) if durations else 0
    return {"message": "Data sent", "batches": len(batches), "avg_time": round(avg, 3)}
