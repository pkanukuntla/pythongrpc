import grpc
from concurrent import futures
import time
import patients_pb2
import patients_pb2_grpc

class PatientService(patients_pb2_grpc.PatientServiceServicer):
    def SendPatientStream(self, request_iterator, context):
        count = 0
        start = time.time()
        for patient in request_iterator:
            count += 1
            # Process each patient if needed
        duration = time.time() - start
        print(f"✅ Received {count} streamed patients in {duration:.3f}s")
        return patients_pb2.StreamResponse(
            message="Streaming complete",
            total_received=count,
            server_time_sec=round(duration, 4)
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    patients_pb2_grpc.add_PatientServiceServicer_to_server(PatientService(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    print("🚀 gRPC streaming server running on port 50051")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
