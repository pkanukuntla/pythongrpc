import grpc
import json
import time
import patients_pb2
import patients_pb2_grpc
import csv
from datetime import datetime

JSON_FILE = "dummy_patients_data.json"

def safe_float(val):
    try:
        return float(val)
    except: return 0.0

def safe_int(val):
    try:
        return int(val)
    except: return 0

def safe_str(val):
    return str(val) if val else ""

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

def generate_patients():
    with open(JSON_FILE, "r") as f:
        data = json.load(f)
        for record in data:
            yield build_patient(record)

def main():
    print("🚀 Starting gRPC streaming client")
    channel = grpc.insecure_channel("localhost:50051")
    stub = patients_pb2_grpc.PatientServiceStub(channel)

    start = time.time()
    response = stub.SendPatientStream(generate_patients())
    elapsed = time.time() - start

    print(f"✅ Streamed {response.total_received} records in {elapsed:.3f}s (server processing: {response.server_time_sec}s)")
    print(f"📝 Server response: {response.message}")

    # Save to CSV log
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "batch_number": 0,  # single batch stream
        "records_sent": response.total_received,
        "round_trip_time_sec": round(elapsed, 4),
        "server_time_sec": response.server_time_sec,
        "status": "success"
    }

    # CSV Logging
    log_file = "grpc_stream_log.csv"
    try:
        with open(log_file, mode="x", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=log_entry.keys())
            writer.writeheader()
            writer.writerow(log_entry)
    except FileExistsError:
        with open(log_file, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=log_entry.keys())
            writer.writerow(log_entry)

    print(f"📝 Stream log saved to {log_file}")

if __name__ == "__main__":
    main()