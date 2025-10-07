import grpc
from concurrent import futures
import time
import patients_pb2
import patients_pb2_grpc

class PatientServiceServicer(patients_pb2_grpc.PatientServiceServicer):
    def SendBatch(self, request, context):
        start = time.time()
        count = len(request.patients)
        elapsed = time.time() - start
        print(f"✅ Received batch of {count} patients in {elapsed:.3f}s")
        return patients_pb2.BatchResponse(
            message="Batch received successfully",
            received_count=count,
            server_time_sec=round(elapsed, 4)
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    patients_pb2_grpc.add_PatientServiceServicer_to_server(PatientServiceServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("🚀 gRPC Server running on port 50051")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
