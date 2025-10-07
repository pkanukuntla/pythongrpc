from fastapi import FastAPI
import pandas as pd
import httpx
from typing import List
import asyncio
import time

app = FastAPI()

SERVER_URL = "http://localhost:8001/api/patients"
CSV_FILE = "dummy_patient_data.csv"
BATCH_SIZE = 1000

# Load CSV only once
df = pd.read_csv(CSV_FILE)

# Convert DataFrame to list of dicts
records = df.to_dict(orient="records")

def chunk_list(data: List[dict], size: int) -> List[List[dict]]:
    return [data[i:i + size] for i in range(0, len(data), size)]

async def send_batch(client: httpx.AsyncClient, batch: List[dict], batch_num: int):
    start_time = time.time()
    response = await client.post(SERVER_URL, json=batch)
    elapsed = time.time() - start_time
    if response.status_code != 200:
        print(f"Batch {batch_num} failed with status {response.status_code}: {response.text}")
    else:
        print(f"Batch {batch_num} sent successfully in {elapsed:.2f} seconds.")
    return elapsed

@app.post("/send-patients/")
async def send_patients():
    batches = chunk_list(records, BATCH_SIZE)
    total_batches = len(batches)
    print(f"Total batches to send: {total_batches}")
    
    async with httpx.AsyncClient() as client:
        tasks = []
        for i, batch in enumerate(batches, 1):
            tasks.append(send_batch(client, batch, i))
        
        # Sequential sending: await tasks one-by-one
        # Use asyncio.gather(*tasks) for parallel sending if needed
        durations = []
        for task in tasks:
            dur = await task
            durations.append(dur)
        
    avg_time = sum(durations) / len(durations) if durations else 0
    return {
        "message": "All batches sent",
        "total_batches": total_batches,
        "average_batch_send_time_sec": round(avg_time, 3)
    }
