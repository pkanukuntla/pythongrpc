from fastapi import FastAPI, Request

app = FastAPI()

@app.post("/api/patients")
async def receive_patients(request: Request):
    data = await request.json()

    if not isinstance(data, list):
        return {"error": "Expected a list of patient records."}

    return {"message": f"✅ Received {len(data)} patient records successfully."}
