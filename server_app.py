from fastapi import FastAPI, Request
import time

app = FastAPI()

@app.post("/api/patients")
async def receive_patients(request: Request):
    start_time = time.time()

    try:
        data = await request.json()
        if not isinstance(data, list):
            return {"error": "Expected a list of patient records."}
        num_records = len(data)
    except Exception as e:
        return {"error": f"Invalid JSON or unexpected format: {e}"}

    elapsed = time.time() - start_time
    print(f"✅ Received batch with {num_records} records in {elapsed:.3f}s")

    return {
        "message": f"Received {num_records} records.",
        "server_processing_time": round(elapsed, 4)
    }
