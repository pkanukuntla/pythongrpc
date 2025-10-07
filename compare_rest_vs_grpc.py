import pandas as pd
import matplotlib.pyplot as plt

# Load CSVs
rest_df = pd.read_csv("100kbatch_logs.csv")
grpc_df = pd.read_csv("grpc_100kbatch_logs.csv")

# Ensure proper sorting
rest_df = rest_df.sort_values("batch_number")
grpc_df = grpc_df.sort_values("batch_number")

# Plot Round Trip Time comparison
plt.figure(figsize=(12, 6))
plt.plot(rest_df["batch_number"], rest_df["round_trip_time_sec"], label="REST - RTT", color="red", marker="o")
plt.plot(grpc_df["batch_number"], grpc_df["round_trip_time_sec"], label="gRPC - RTT", color="green", marker="x")
plt.xlabel("Batch Number")
plt.ylabel("Round Trip Time (sec)")
plt.title("REST vs gRPC - Round Trip Time per Batch")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("rest_vs_grpc_100krtt.png")
plt.show()

# Optional: Server processing time comparison
plt.figure(figsize=(12, 6))
plt.plot(rest_df["batch_number"], rest_df["server_time_sec"], label="REST - Server Time", color="blue", marker="o")
plt.plot(grpc_df["batch_number"], grpc_df["server_time_sec"], label="gRPC - Server Time", color="orange", marker="x")
plt.xlabel("Batch Number")
plt.ylabel("Server Time (sec)")
plt.title("REST vs gRPC - Server Processing Time per Batch")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("rest_vs_grpc_100kserver_time.png")
plt.show()
