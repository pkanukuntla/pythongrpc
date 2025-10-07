import grpc
import json
import time
import csv
from datetime import datetime
import patients_pb2
import patients_pb2_grpc

# Config
BATCH_SIZE = 1000
JSON_FILE = "dummy_patients_data.json"
LOG_CSV = "grpc_100kbatch_logs.csv"
LOG_JSON = "grpc_100kbatch_logs.json"
batch_logs = []

# ---------------- Helper Functions ----------------

def load_data():
    with open(JSON_FILE) as f:
        return json.load(f)

def chunk_data(data, size):
    return [data[i:i + size] for i in range(0, len(data), size)]

def safe_float(val):
    try:
        return float(val)
    except (ValueError, TypeError):
        return 0.0

def safe_int(val):
    try:
        return int(val)
    except (ValueError, TypeError):
        return 0

def safe_str(val):
    return str(val) if val is not None else ""

def build_patient(record):
    return patients_pb2.Patient(
        patient_id=safe_str(record.get("patient_id")),
        first_name=safe_str(record.get("first_name")),
        last_name=safe_str(record.get("last_name")),
        gender=safe_str(record.get("gender")),
        dob=safe_str(record.get("dob")),
        email=safe_str(record.get("email")),
        phone_number=safe_str(record.get("phone_number")),
        address=safe_str(record.get("address")),
        city=safe_str(record.get("city")),
        state=safe_str(record.get("state")),
        zip_code=safe_str(record.get("zip_code")),
        country=safe_str(record.get("country")),
        ssn=safe_str(record.get("ssn")),
        blood_type=safe_str(record.get("blood_type")),
        height_cm=safe_float(record.get("height_cm")),
        weight_kg=safe_float(record.get("weight_kg")),
        bmi=safe_float(record.get("bmi")),
        smoker=safe_str(record.get("smoker")),
        alcohol_consumption=safe_str(record.get("alcohol_consumption")),
        exercise_frequency=safe_str(record.get("exercise_frequency")),
        chronic_conditions=safe_int(record.get("chronic_conditions")),
        medications=safe_int(record.get("medications")),
        allergies=safe_str(record.get("allergies")),
        insurance_provider=safe_str(record.get("insurance_provider")),
        insurance_policy_number=safe_str(record.get("insurance_policy_number")),
        last_visit=safe_str(record.get("last_visit")),
        next_appointment=safe_str(record.get("next_appointment")),
    )

def save_logs():
    if not batch_logs:
        return

    # Save CSV
    with open(LOG_CSV, mode="w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=batch_logs[0].keys())
        writer.writeheader()
        writer.writerows(batch_logs)

    # Save JSON
    with open(LOG_JSON, mode="w", encoding="utf-8") as jsonfile:
        json.dump(batch_logs, jsonfile, indent=2)

# ---------------- gRPC Client ----------------

def main():
    data = load_data()
    batches = chunk_data(data, BATCH_SIZE)
    print(f"🚀 Sending {len(data)} records in {len(batches)} batches via gRPC...")

    channel = grpc.insecure_channel("localhost:50051")
    stub = patients_pb2_grpc.PatientServiceStub(channel)

    for i, batch in enumerate(batches, 1):
        patients_list = [build_patient(rec) for rec in batch]
        batch_request = patients_pb2.PatientBatch(patients=patients_list)

        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "batch_number": i,
            "records_sent": len(batch),
            "round_trip_time_sec": None,
            "server_time_sec": None,
            "status": "failed"
        }

        try:
            start = time.time()
            response = stub.SendBatch(batch_request)
            rtt = time.time() - start

            log_entry["round_trip_time_sec"] = round(rtt, 4)
            log_entry["server_time_sec"] = response.server_time_sec
            log_entry["status"] = "success"

            print(f"✅ Batch {i}: {len(batch)} records | RTT: {rtt:.3f}s | Server time: {response.server_time_sec}s")

        except Exception as e:
            log_entry["status"] = f"Exception: {str(e)}"
            print(f"❌ Batch {i} failed with error: {e}")

        batch_logs.append(log_entry)

    # Save to disk
    save_logs()
    print(f"\n📝 Batch logs saved to: {LOG_CSV}, {LOG_JSON}")

if __name__ == "__main__":
    main()
