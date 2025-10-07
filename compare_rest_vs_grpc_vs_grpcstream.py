import pandas as pd
import matplotlib.pyplot as plt

# Load REST and gRPC batch logs
rest = pd.read_csv("100kbatch_logs.csv")
grpc = pd.read_csv("grpc_100kbatch_logs.csv")
grpc_stream = pd.read_csv("grpc_stream_log.csv")  # 1 row

# Sort by batch number
rest = rest.sort_values("batch_number")
grpc = grpc.sort_values("batch_number")

# --- Round Trip Time Comparison ---
plt.figure(figsize=(12, 6))
plt.plot(rest["batch_number"], rest["round_trip_time_sec"], label="REST (Batch)", color="red", marker="o")
plt.plot(grpc["batch_number"], grpc["round_trip_time_sec"], label="gRPC (Batch)", color="green", marker="x")
plt.axhline(y=grpc_stream["round_trip_time_sec"][0], color="blue", linestyle="--", label="gRPC (Streaming Total RTT)")

plt.xlabel("Batch Number")
plt.ylabel("Round Trip Time (sec)")
plt.title("REST vs gRPC Batch vs gRPC Streaming - RTT")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("rtt_comparison.png")
plt.show()

# --- Server Time Comparison ---
plt.figure(figsize=(12, 6))
plt.plot(rest["batch_number"], rest["server_time_sec"], label="REST (Batch)", color="red", marker="o")
plt.plot(grpc["batch_number"], grpc["server_time_sec"], label="gRPC (Batch)", color="green", marker="x")
plt.axhline(y=grpc_stream["server_time_sec"][0], color="blue", linestyle="--", label="gRPC (Streaming Total Server Time)")

plt.xlabel("Batch Number")
plt.ylabel("Server Processing Time (sec)")
plt.title("REST vs gRPC Batch vs gRPC Streaming - Server Time")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("server_time_comparison.png")
plt.show()

# --- Total Duration Summary (Optional Pie Chart) ---
total_rest = rest["round_trip_time_sec"].sum()
total_grpc = grpc["round_trip_time_sec"].sum()
total_stream = grpc_stream["round_trip_time_sec"][0]

plt.figure(figsize=(8, 6))
plt.bar(["REST (Batch)", "gRPC (Batch)", "gRPC (Stream)"], [total_rest, total_grpc, total_stream], color=["red", "green", "blue"])
plt.title("Total Transmission Time Comparison")
plt.ylabel("Total Time (sec)")
plt.tight_layout()
plt.savefig("total_time_comparison.png")
plt.show()
